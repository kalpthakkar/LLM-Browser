import os
import json
import random
from pathlib import Path
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
from firefox_profile_manager import FirefoxProfileManager

load_dotenv()

class BrowserManager:
    """
    Manages Playwright browser with Tor proxy and anti-detection stealth mode.
    Optimized for ChatGPT automation while avoiding bot detection.
    """
    
    # List of realistic user agents
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36 Edg/118.0.0.0',
    ]
    
    def __init__(self, tor_proxy='socks5://127.0.0.1:9050', firefox_path=None):
        """
        Initialize BrowserManager with anti-detection features.

        :param tor_proxy: Tor SOCKS5 proxy address
        :param firefox_path: Path to Firefox executable
        """
        self.tor_proxy = tor_proxy
        self.firefox_path = firefox_path or os.getenv('FIREFOX_PATH')
        self.playwright = None
        self.browser = None
        self.profile_dir = None
        self.user_agent = random.choice(self.USER_AGENTS)

    def start_browser(self, headless: bool = True):
        """
        Start Playwright browser with Tor proxy and anti-detection measures.
        
        Args:
            headless (bool): Whether to run the browser in headless mode. Defaults to True.
        """
        try:
            if self.browser and self.browser.is_connected():
                print("✅ Browser is already running")
                return

            if not self.playwright:
                self.playwright = sync_playwright().start()
            
            # Prepare launch arguments
            launch_args = {
                'proxy': {'server': self.tor_proxy},
                'headless': headless,
                'args': [
                    '--no-remote',
                    '--new-instance',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-resources',
                    '--disable-breakpad',
                    '--disable-client-side-phishing-detection',
                    '--disable-component-extensions-with-background-pages',
                    '--disable-default-apps',
                    '--disable-hang-monitor',
                    '--disable-popup-blocking',
                    '--disable-prompt-on-repost',
                    '--disable-sync',
                    '--metrics-recording-only',
                    '--safebrowsing-disable-auto-update',
                ]
            }
            
            # If Firefox path is provided, use it
            if self.firefox_path:
                firefox_path_resolved = str(Path(self.firefox_path).resolve())
                if os.path.exists(firefox_path_resolved):
                    print(f"Using Firefox from: {firefox_path_resolved}")
                    launch_args['executable_path'] = firefox_path_resolved
                else:
                    print(f"Firefox path not found at {firefox_path_resolved}, using default Playwright Firefox")
            
            self.browser = self.playwright.firefox.launch(**launch_args)
            print(f"✅ Browser started with Tor proxy and stealth mode. User-Agent: {self.user_agent[:50]}...")
            
        except Exception as e:
            print(f"❌ Failed to start browser: {e}")
            raise

    def open(self, headless: bool = True):
        """
        Open the browser instance if it is not already running.
        
        Args:
            headless (bool): Whether to run the browser in headless mode. Defaults to True.
        """
        self.start_browser(headless=headless)

    def close_browser(self):
        """
        Close the current browser instance while keeping Playwright running.
        """
        if self.browser:
            try:
                self.browser.close()
            except Exception as e:
                print(f"⚠️  Error closing browser instance: {e}")
            finally:
                self.browser = None

    def create_context(self):
        """
        Create a new browser context with anti-detection measures and clean session.
        """
        try:
            # Create context with anti-detection settings
            context = self.browser.new_context(
                user_agent=self.user_agent,
                viewport={'width': 1920, 'height': 1080},
                ignore_https_errors=True,
                locale='en-US',
                timezone_id='America/New_York',
                geolocation=None,  # Will use Tor IP
                permissions=[]
            )
            
            # Inject stealth scripts to hide Playwright/automation detection
            self._inject_stealth_scripts(context)
            
            return context
            
        except Exception as e:
            print(f"❌ Failed to create context: {e}")
            raise

    def _inject_stealth_scripts(self, context):
        """
        Inject scripts to hide Playwright automation detection.
        
        :param context: Playwright context to inject scripts into
        """
        try:
            stealth_script = """
            // Hide webdriver property
            Object.defineProperty(navigator, 'webdriver', {
              get: () => false,
            });
            
            // Override chrome property
            window.chrome = {
              runtime: {}
            };
            
            // Override permissions.query to avoid detection
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => {
              if (parameters.name === 'notifications') {
                return Promise.resolve({ state: Notification.permission });
              }
              return originalQuery(parameters);
            };
            
            // Remove headless flag
            Object.defineProperty(navigator, 'headless', {
              get: () => false,
            });
            
            // Fix user agent in navigator
            Object.defineProperty(navigator, 'userAgent', {
              get: function() {
                return this._userAgent || 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36';
              }
            });
            
            // Hide Playwright/Puppeteer specific properties
            delete navigator.__proto__.webdriver;
            """
            
            # Add init script to every page in the context
            context.add_init_script(stealth_script)
            print("✅ Stealth scripts injected into context")
            
        except Exception as e:
            print(f"⚠️  Failed to inject stealth scripts: {e}")

    def clear_session(self, page):
        """
        Clear all cookies, localStorage, sessionStorage, and indexedDB from the page.
        
        :param page: Playwright page object
        """
        try:
            # Clear cookies
            page.context.clear_cookies()
            
            # Clear localStorage, sessionStorage, and indexedDB using async evaluation
            page.evaluate("""
                async () => {
                    localStorage.clear();
                    sessionStorage.clear();

                    if (window.indexedDB && indexedDB.databases) {
                        const dbs = await indexedDB.databases();
                        for (const db of dbs) {
                            if (db.name) {
                                indexedDB.deleteDatabase(db.name);
                            }
                        }
                    }
                }
            """)
            
            print("✅ Session cleared (cookies, localStorage, sessionStorage, indexedDB)")
            
        except Exception as e:
            print(f"⚠️  Error clearing session: {e}")

    def stop_browser(self):
        """
        Stop the browser and Playwright.
        """
        if self.browser:
            try:
                self.browser.close()
            except Exception:
                pass
            self.browser = None
        if self.playwright:
            try:
                self.playwright.stop()
            except Exception:
                pass
            self.playwright = None
        print("✅ Browser stopped.")