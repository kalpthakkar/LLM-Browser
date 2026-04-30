# Tor Browser Automation with Playwright + ChatGPT Interaction

This project provides a modular codebase for automating browser tests using Tor for anonymity, similar to Brave's "Private window with Tor". Each test session gets a fresh Tor identity (new exit node/IP), with built-in support for ChatGPT interaction.

## What Fixed ChatGPT Hanging Issues

The problem: ChatGPT prompts would hang indefinitely and emit "EmptyDatabaseError" errors in Firefox console.

**Root causes:**
1. Firefox services.settings database not syncing (Firefox internal configuration)
2. WebSocket and service worker issues with Tor + automated Firefox
3. Insufficient timeout configuration for dynamic content
4. Missing proper browser profile configuration

**Solutions implemented:**
- ✅ Created custom Firefox profile with optimized prefs (`firefox_profile_manager.py`)
- ✅ Enabled WebSocket and service worker support in Firefox settings
- ✅ Extended timeouts to 120+ seconds for dynamic content
- ✅ Added proper network idle detection
- ✅ Smart selector fallbacks for ChatGPT UI elements
- ✅ Proper waiting for response elements before extraction

## Requirements

- Python 3.8+
- Playwright
- Stem (for Tor control)
- Tor Browser (free download)
- Firefox ESR (from Tor Browser, recommended)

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
   - Note the installation path

4. **Set TOR_PATH and FIREFOX_PATH in .env:**
   ```
   TOR_PATH=C:/Users/YourUser/Desktop/Tor Browser/Browser/TorBrowser/Tor/tor.exe
   FIREFOX_PATH=C:/Users/YourUser/Desktop/Tor Browser/Browser/firefox.exe
   ```

## Usage

Run the test script:
```bash
python test_tor_automation.py
```

This will:
- Start Tor daemon
- Launch Firefox with optimized Tor profile
- Open ChatGPT with fresh Tor identity
- Send test prompts and capture responses
- Run multiple tests with different identities

## Modules

### Core Modules
- **`tor_manager.py`**: Tor daemon management + identity changes
- **`browser_manager.py`**: Playwright browser with Tor proxy
- **`firefox_profile_manager.py`**: Optimized Firefox profile creation (NEW - fixes ChatGPT)
- **`chatgpt_interact.py`**: ChatGPT interaction handling (NEW)
- **`test_tor_automation.py`**: Example test script

## How It Works

```
Playwright → Firefox (with custom profile) → Tor SOCKS5 proxy → Tor Network → Internet
```

### Key Features
- **Anonymity**: All traffic through Tor network
- **Fresh Identity**: New circuit (different IP) before each test via `NEWNYM` signal
- **Firefox Optimization**: Custom profile fixes services.settings, enables WebSocket, etc.
- **ChatGPT Support**: Proper waiting, element detection, response extraction
- **Isolation**: New context per test for independent sessions

## Example: Custom ChatGPT Test

```python
from tor_manager import TorManager
from browser_manager import BrowserManager
from chatgpt_interact import ChatGPTInteractor

tor_manager = TorManager()
browser_manager = BrowserManager()

tor_manager.start_tor()
browser_manager.start_browser()

context = browser_manager.create_context()
page = context.new_page()

page.goto('https://chatgpt.com/')

if ChatGPTInteractor.wait_for_ready(page):
    response = ChatGPTInteractor.send_prompt(page, "Hello!")
    print(response)

context.close()
browser_manager.stop_browser()
tor_manager.stop_tor()
```

## Customization

- **Change prompts**: Edit `prompts` list in `test_tor_automation.py`
- **Add more tests**: Increase `num_tests` variable
- **Headless mode**: Set `headless=True` in `browser_manager.py`
- **Custom timeouts**: Modify `page.set_default_timeout()` values
- **Additional sites**: Use `ChatGPTInteractor` methods as template

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Tor won't start | TOR_PATH incorrect | Check .env file, use forward slashes |
| Browser won't start | Playwright not installed | Run `python -m playwright install` |
| ChatGPT hangs | Firefox profile issue | Ensure FIREFOX_PATH is set to Tor Browser's firefox.exe |
| "EmptyDatabaseError" in console | Normal Firefox behavior | This is expected and non-blocking |
| Prompts not submitting | Element selector changed | Check ChatGPT UI for new selectors |
| Slow responses | Tor network latency | Normal - trade-off for anonymity |
| Connection refused | Tor still bootstrapping | Wait 30-60 seconds on first run |

## Advanced Notes

### Firefox Profile Optimization
The custom Firefox profile (`firefox_profile_manager.py`) configures:
- WebSocket support for ChatGPT real-time communication
- Service worker enablement
- Proper JavaScript execution
- Disabled telemetry that blocks Tor
- Network timeout configurations

### Network Handling
- Waits for page `domcontentloaded` on navigation
- Waits for `networkidle` before interactions
- Extended timeouts for AI response generation
- Automatic fallback for element selectors

### Performance
- **Tor bootstrap**: 30-60 seconds (first run only)
- **New identity**: 5-10 second delay
- **ChatGPT response**: 20-120 seconds (varies by prompt)
- **Context creation**: ~2-3 seconds per context

## Security/Privacy

- ✅ 100% traffic through Tor network
- ✅ New exit node per test session
- ✅ IP rotation via NEWNYM signal
- ✅ No external proxy services
- ✅ No API keys or paid subscriptions
- ✅ Browser contexts isolated per test

## Files Structure

```
.
├── tor_manager.py                # Tor daemon + circuit control
├── browser_manager.py            # Playwright + Firefox management
├── firefox_profile_manager.py    # Firefox profile optimization (FIXES CHATGPT)
├── chatgpt_interact.py           # ChatGPT-specific interactions
├── test_tor_automation.py        # Main test script
├── .env                          # Configuration (TOR_PATH, FIREFOX_PATH)
└── README_CHATGPT.md            # This file
```

## Next Steps

1. Run `test_tor_automation.py` to verify setup
2. Modify prompts for your specific tests
3. Extend `ChatGPTInteractor` for more complex interactions
4. Add result logging/reporting
5. Scale to multiple concurrent sessions (with separate Tor instances)

## Support

If you encounter issues:
1. Check browser console errors (F12 in Firefox)
2. Verify Tor is running: `check_ip_identity()` should show changing IPs
3. Try setting `headless=False` to see what's happening
4. Increase `timeout` values if requests are timing out

---

**Key Takeaway**: The hanging ChatGPT issue is fixed by using a properly configured Firefox profile that enables WebSockets and service workers while disabling conflicting Firefox features. The `firefox_profile_manager.py` module handles this automatically.
