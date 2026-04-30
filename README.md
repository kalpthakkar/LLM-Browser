# Anonymous ChatGPT Automation with Tor + Playwright

Automate ChatGPT interactions anonymously using Tor for privacy and Playwright for browser automation. Each session gets a fresh Tor identity (new exit node/IP), and all browser storage is cleared between runs.

## Features

- **Anonymous Sessions**: Fresh Tor identity for each session with automatic circuit rotation
- **Session Lifecycle Management**: Full control over session start, reset, close, and clear operations
- **Prompt Chains**: Queue multiple prompts with intelligent retry logic and error handling
- **Robust Response Parsing**: Multi-stage parsing (JSON → Python literals → raw text) with fallback
- **Anti-Detection Stealth**: JS injection to hide automation signals and spoof user agents
- **Storage Clearing**: Complete cleanup of cookies, localStorage, sessionStorage, and indexedDB for privacy
- **Headless Mode Control**: Toggle between visible (debugging) and headless (production) execution
- **Flexible API**: Simple start/send/close workflow or advanced session reuse patterns

## Requirements

- Python 3.8+
- Playwright
- Stem (for Tor control)
- Tor Browser (free download)

## Installation

1. **Install Python packages:**
   ```bash
   pip install playwright stem python-dotenv
   ```

2. **Install Playwright browsers:**
   ```bash
   python -m playwright install
   ```

3. **Download Tor Browser:**
   - Go to https://www.torproject.org/download/
   - Download and install Tor Browser for Windows
   - Note the installation path (e.g., `C:\Users\YourUser\Desktop\Tor Browser\`)

4. **Configure environment:**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and set `TOR_PATH` to your Tor Browser installation:
     ```
     TOR_PATH=C:\Users\YourUser\Tor Browser\Browser\TorBrowser\Tor\tor.exe
     ```
   - **⚠️ IMPORTANT**: Never commit `.env` to version control (it's in `.gitignore`)

## Quick Start

### Single Prompt

```python
from chatgpt import ChatGPT

chain = ChatGPT()
result = chain.prompt_chain(
    prompts=["What is Python?"],
    headless=True  # Run in headless mode
)

if result.success:
    print(result.responses[0].parsed_text)
else:
    print(f"Error: {result.error_message}")
```

### Prompt Chain with Session Reuse

```python
chain = ChatGPT()

result = chain.prompt_chain(
    prompts=[
        "Explain quantum computing",
        "Now explain it for a 5-year-old",
        "List 3 real-world applications"
    ],
    leave_session_opened=True,
    get_parsed_response=True,
    allow_retry=True,
    max_retry=2
)

for i, response in enumerate(result.responses, 1):
    print(f"Prompt {i}: {response.parsed_text}")

chain.close_session()
```

### Advanced: Manual Session Management

```python
chain = ChatGPT()

# Start with fresh identity and headless mode
chain.start_session(fresh_identity=True, headless=True)

# Send prompts
response = chain.send_prompt("Hello, how are you?")
print(response.parsed_text)

# Reset with new Tor identity if needed
chain.reset_session(fresh_identity=True, headless=True)

# Clear session storage (cookies, localStorage, etc.)
chain.clear_session()

# Close everything
chain.close_session()
```

## Core Modules

- **`chatgpt.py`**: Main automation class managing browser, Tor, and ChatGPT interactions
- **`browser_manager.py`**: Browser lifecycle with Tor proxy and anti-detection stealth
- **`tor_manager.py`**: Tor daemon control and identity rotation
- **`chatgpt_interact.py`**: Low-level ChatGPT page interactions and response polling
- **`core/description_parser.py`**: Response parsing and formatting (JSON, Python literals, fallback)
- **`core/models.py`**: Data models for prompts, responses, and chains

## Architecture

```
Browser Session Flow:
start_session() → Launch Tor + Firefox + Stealth JS
    ↓
send_prompt() / prompt_chain() → Queue and execute prompts
    ↓
Response Parsing → Multi-stage parse (JSON → Python → raw text)
    ↓
clear_session() → Wipe all storage (optional)
    ↓
reset_session() / close_session() → Cleanup
```

## Configuration

### Headless Mode

- `headless=True` (default): Production mode, browser runs invisibly
- `headless=False`: Debugging mode, browser visible for inspection

```python
chain.start_session(fresh_identity=True, headless=False)  # See what's happening
```

### Retry Logic

```python
result = chain.prompt_chain(
    prompts=["Your prompt"],
    allow_retry=True,      # Enable retries
    max_retry=3,           # Max 3 attempts per prompt
    reset_on_first_failure=True  # Reset Tor identity on failure
)
```

### Response Parsing

Responses are parsed in stages:
1. **JSON parsing**: Try to extract structured JSON
2. **Python literals**: Fallback to Python literal evaluation
3. **Raw text**: Return unparsed response if all else fails

Access parsed response:
```python
response = chain.send_prompt("Your prompt")
print(response.parsed_text)  # Clean, parsed response
print(response.raw_response)  # Original response
```

## Notes

- First Tor bootstrap may take 20-40 seconds
- Each session starts with a fresh Tor circuit (new IP)
- Browser storage is isolated between sessions
- For production, implement proper error handling and logging
- Respect rate limits when automating ChatGPT queries

## Troubleshooting

- **Tor fails to start**: Check TOR_PATH in .env and file permissions
- **Browser won't launch**: Ensure Playwright browsers installed (`python -m playwright install`)
- **Response parsing fails**: Check parsed_text vs raw_response to diagnose
- **Tor connection timeout**: Increase bootstrap wait time or check internet connection
- **ChatGPT detection**: Add delays, vary user agents, check stealth JS injection

## Environment Variables

All environment variables are managed via `.env` file (git-ignored for security):

1. **Copy the example:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your values:**
   ```
   TOR_PATH=C:\Users\YourUser\Tor Browser\Browser\TorBrowser\Tor\tor.exe
   ```

3. **Never commit `.env`** - it's automatically ignored by `.gitignore`

### Available Variables

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `TOR_PATH` | Yes | Path to `tor.exe` from Tor Browser | `C:/Users/User/Tor Browser/.../tor.exe` |
| `FIREFOX_PATH` | No | Custom Firefox ESR binary (advanced) | `C:/Program Files/Firefox/firefox.exe` |