#!/usr/bin/env python3
"""
Synthetic prompt-chain test for Playwright-based ChatGPT automation.
"""

from chatgpt import ChatGPT


def run_synthetic_prompt_chain():
    chain = ChatGPT()

    prompts = [
        "Greet me",
        {
            "prompt": "Please answer in a single sentence: what is the capital of France?",
            "timeout": 120
        },
        {
            "prompt": "Provide a JSON object with keys 'country' and 'capital' for France.",
            "timeout": 120
        }
    ]

    result = chain.prompt_chain(
        prompts=prompts,
        leave_session_opened=False,
        get_parsed_response=True,
        allow_retry=True,
        max_retry=1,
        reset_on_first_failure=True,
        headless=True
    )

    print("\n=== Prompt Chain Result ===")
    print(f"success: {result.success}")
    print(f"errors: {result.errors}")
    for index, payload in enumerate(result.payload, start=1):
        print(f"\nPrompt #{index}: {payload.prompt}")
        print(f"success: {payload.success}")
        print(f"duration: {payload.duration:.1f}s")
        print(f"raw_text: {payload.raw_text}")
        print(f"parsed: {payload.parsed}")


if __name__ == "__main__":
    run_synthetic_prompt_chain()
