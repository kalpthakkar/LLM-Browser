# Tor Browser Automation with Playwright

This project provides a modular codebase for automating browser tests using Tor for anonymity, similar to Brave's "Private window with Tor". Each test session gets a fresh Tor identity (new exit node/IP).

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

4. **Set TOR_PATH in .env:**
   - Open `.env` file
   - Set `TOR_PATH` to the path of `tor.exe`
   - Example: `TOR_PATH=C:\Users\YourUser\Desktop\Tor Browser\Browser\TorBrowser\Tor\tor.exe`

## Usage

Run the test script:
```bash
python test_tor_automation.py
```

This will:
- Start Tor daemon
- Launch Firefox with Tor proxy
- Open Google 3 times, each with a new Tor identity
- Stop everything

## Modules

- `tor_manager.py`: Handles Tor daemon start/stop and identity changes
- `browser_manager.py`: Manages Playwright browser with Tor proxy
- `test_tor_automation.py`: Example test script

## How It Works

- Tor provides SOCKS5 proxy on localhost:9050
- Playwright Firefox uses this proxy for all traffic
- Before each test, sends NEWNYM signal to Tor for new circuit (different IP)
- Browser contexts are isolated for each test

## Customization

- Change `num_tests` in `test_tor_automation.py` for more runs
- Modify browser options in `BrowserManager.start_browser()`
- Add your own tests in the loop

## Notes

- First run may take longer as Tor bootstraps
- Ensure no firewall blocks Tor ports (9050, 9051)
- For production, handle exceptions and logging better
- Tor exit nodes cycle automatically, providing geo diversity

## Troubleshooting

- If Tor fails to start: Check TOR_PATH and permissions
- If browser fails: Ensure Playwright browsers installed
- If connection fails: Wait longer for Tor bootstrap or check internet