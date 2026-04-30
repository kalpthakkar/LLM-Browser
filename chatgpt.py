from __future__ import annotations

import json
import re
import time
import random
import ast
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union

from browser_manager import BrowserManager
from tor_manager import TorManager
from chatgpt_interact import ChatGPTInteractor

PromptInput = Union[str, Dict[str, Any]]


@dataclass
class PromptSpec:
    prompt: str
    timeout: Optional[float] = None
    remove_unicode_punctuation: bool = False
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def normalize(cls, prompt: PromptInput) -> PromptSpec:
        if isinstance(prompt, str):
            return cls(prompt=prompt)

        if isinstance(prompt, dict):
            return cls(
                prompt=prompt.get("prompt") or prompt.get("text") or "",
                timeout=prompt.get("timeout"),
                remove_unicode_punctuation=prompt.get("remove_unicode_punctuation", False),
                extra={k: v for k, v in prompt.items() if k not in {"prompt", "text", "timeout", "remove_unicode_punctuation"}}
            )

        raise TypeError(f"Invalid prompt type: {type(prompt)}")


@dataclass
class PromptResponse:
    prompt: str
    success: bool = False
    raw_text: Optional[str] = None
    parsed: Optional[Any] = None
    error: Optional[str] = None
    duration: float = 0.0


@dataclass
class PromptChainResponse:
    success: bool = False
    payload: List[PromptResponse] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


def parse_literal(text: str, safe: bool = True) -> Any | None:
    """
    Safely converts a string representing a Python literal into the corresponding Python object.
    
    Handles:
        - Numbers (int, float)
        - Strings
        - Booleans
        - None
        - Lists, tuples
        - Dictionaries
        - Nested combinations of the above
    
    Args:
        text (str): The string containing the Python literal.
        safe (bool, optional): If True, return None on parse failure. 
                               If False, raise ValueError. Defaults to True.
        
    Returns:
        Any or None: The Python object represented by the string, or None if safe=True and parsing fails.
        
    Raises:
        ValueError: If safe=False and the input string cannot be parsed.
    """
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError) as e:
        if safe:
            return None
        else:
            raise ValueError(f"Failed to parse literal from string: {e}") from e


def safe_load_json(text: str) -> tuple[bool, Any]:
    """
    Safely loads JSON from a string.
    
    Returns:
        tuple: (is_valid_json, parsed_object_or_error)
    """
    try:
        return True, json.loads(text)
    except json.JSONDecodeError:
        return False, None


def convert_jsonic_response_to_dict(response: str) -> dict | None:
    
    def extract_json_object(text: str) -> str | None:
        if not isinstance(text, str):
            return None

        start = text.find("{")
        if start == -1:
            return None

        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i+1]

        return None
       
    def repair_broken_markdown_json(text: str) -> str:
        """
        Repairs cases like:
        {"value":"[https://x"}](https://x%22})
        → {"value":"https://x"}
        """

        if not isinstance(text, str):
            return text

        # Extract URL inside broken markdown
        match = re.search(r'\[\s*(https?://[^\s"\]]+)', text)
        if not match:
            return text

        url = match.group(1)

        # Replace entire value field safely
        return re.sub(
            r'"value"\s*:\s*"[^"]*"',
            f'"value":"{url}"',
            text
        )
           
    def normalize_scalar(value):
        if value is None:
            return None

        if not isinstance(value, str):
            return value

        value = value.strip()

        # Strip stray markdown artifacts
        value = re.sub(r'^\[|\]$', '', value)

        return value

    if not isinstance(response, str):
        return response if isinstance(response, dict) else None

    # 1️⃣ Cleanup
    text = re.sub(r"```[a-zA-Z]*\s*", "", response).replace("```", "")
    text = text.replace("\xa0", " ").replace("\r", "").replace("\n", "").strip()

    # 2️⃣ Extract JSON only
    json_text = extract_json_object(text)
    if not json_text:
        return None

    # 3️⃣ Repair broken markdown hybrids
    json_text = repair_broken_markdown_json(json_text)

    # 4️⃣ Parse
    is_json, parsed = safe_load_json(json_text)
    if not is_json or not isinstance(parsed, dict):
        return None

    # 5️⃣ Normalize values
    for k, v in parsed.items():
        parsed[k] = normalize_scalar(v)

    return parsed


class ChatGPT:
    """
    Full Playwright-based ChatGPT prompt chain workflow.

    This class manages the browser, Tor identity, prompt queue,
    retry handling, and optional parsed JSON/text responses.
    """

    def __init__(
        self,
        browser_manager: Optional[BrowserManager] = None,
        tor_manager: Optional[TorManager] = None,
    ):
        self.browser_manager = browser_manager or BrowserManager()
        self.tor_manager = tor_manager or TorManager()
        self.context = None
        self.page = None
        self.session_opened = False

    def start_session(self, fresh_identity: bool = True, headless: bool = True):
        """
        Start a new ChatGPT session with Tor anonymity.
        
        Args:
            fresh_identity (bool): Whether to request a new Tor identity. Defaults to True.
            headless (bool): Whether to run the browser in headless mode. Defaults to True.
        """
        self.tor_manager.start_tor()
        if fresh_identity:
            self.tor_manager.new_identity()

        self.browser_manager.open(headless=headless)
        self._open_context()
        self.open_chatgpt()
        self.session_opened = True

    def _open_context(self):
        if self.context:
            try:
                self.context.close()
            except Exception:
                pass

        self.context = self.browser_manager.create_context()
        self.page = self.context.new_page()
        self.page.set_default_navigation_timeout(180000)
        self.page.set_default_timeout(180000)

    def open_chatgpt(self):
        if not self.page:
            raise RuntimeError("Browser page is not initialized")

        self.page.goto("https://chatgpt.com/", wait_until="domcontentloaded", timeout=120000)
        time.sleep(1.5)

        if not ChatGPTInteractor.wait_for_ready(self.page, timeout=120000):
            raise RuntimeError("ChatGPT failed to become ready")

    def clear_session(self):
        if not self.page:
            raise RuntimeError("No active page to clear session")
        self.browser_manager.clear_session(self.page)

    def reset_session(self, fresh_identity: bool = True, headless: bool = True):
        print("🔄 Resetting ChatGPT session")
        self.close_session(stop_tor=False)
        self.start_session(fresh_identity=fresh_identity, headless=headless)

    def close_session(self, stop_tor: bool = True):
        if self.context:
            try:
                self.context.close()
            except Exception:
                pass
            self.context = None
            self.page = None

        if stop_tor:
            self.tor_manager.stop_tor()

        self.browser_manager.stop_browser()
        self.session_opened = False

    def prompt_chain(
        self,
        prompts: List[PromptInput],
        leave_session_opened: bool = False,
        get_parsed_response: bool = False,
        allow_retry: bool = True,
        max_retry: int = 1,
        reset_on_first_failure: bool = True,
        headless: bool = True,
    ) -> PromptChainResponse:
        normalized_prompts = [PromptSpec.normalize(p) for p in prompts]
        response = PromptChainResponse(success=True)

        if not self.session_opened:
            self.start_session(fresh_identity=True, headless=headless)

        for prompt_spec in normalized_prompts:
            prompt_response = PromptResponse(prompt=prompt_spec.prompt)
            attempt = 0
            last_error = None
            while attempt <= max_retry:
                attempt += 1
                start_ts = time.time()
                try:
                    if not self.session_opened:
                        self.start_session(fresh_identity=True, headless=headless)

                    raw_text = ChatGPTInteractor.send_prompt_final(
                        self.page,
                        prompt_spec.prompt,
                        timeout=prompt_spec.timeout or 180000,
                    )

                    duration = time.time() - start_ts
                    prompt_response.duration = duration

                    if raw_text:
                        prompt_response.raw_text = raw_text.strip()
                        prompt_response.parsed = self._parse_response(raw_text, get_parsed_response)
                        prompt_response.success = True
                        print(f"✅ Prompt succeeded in {duration:.1f}s")
                        break

                    last_error = "No response extracted from ChatGPT"
                    prompt_response.error = last_error
                    prompt_response.success = False

                except Exception as exc:
                    duration = time.time() - start_ts
                    prompt_response.duration = duration
                    last_error = str(exc)
                    prompt_response.error = last_error
                    prompt_response.success = False
                    print(f"⚠️ Prompt attempt failed: {last_error}")

                if prompt_response.success:
                    break

                if allow_retry and attempt <= max_retry:
                    if attempt == 1 and reset_on_first_failure:
                        print("🔁 Resetting session and retrying prompt")
                        try:
                            self.reset_session(fresh_identity=True, headless=headless)
                        except Exception as exc:
                            print(f"⚠️ Failed to reset session: {exc}")
                            break
                    else:
                        print(f"🔁 Retrying prompt (attempt {attempt + 1}/{max_retry + 1})")
                        time.sleep(2)
                else:
                    break

            if not prompt_response.success:
                response.errors.append(prompt_response.error or "Unknown prompt failure")

            response.payload.append(prompt_response)

        response.success = len(response.errors) == 0

        if not leave_session_opened:
            self.close_session()

        return response

    def _parse_response(self, raw_text: str, get_parsed_response: bool):
        if not get_parsed_response:
            return raw_text

        # Try to parse as JSON first (robust)
        parsed = convert_jsonic_response_to_dict(raw_text)
        if parsed is not None:
            return parsed

        # Try to parse as Python literal
        parsed = parse_literal(raw_text, safe=True)
        if parsed is not None:
            return parsed

        # Fallback to raw text
        return raw_text
