#!/usr/bin/env python3
"""
Final test: Tor + ChatGPT automation with anti-detection stealth mode.
Full session clearing for complete anonymity and bot detection avoidance.
"""

from tor_manager import TorManager
from browser_manager import BrowserManager
from chatgpt_interact import ChatGPTInteractor
import time

def test_tor_chatgpt():
    """Test ChatGPT with Tor anonymity and anti-detection measures."""
    print("🚀 Starting Tor + ChatGPT automation test with anti-detection stealth...\n")

    # Initialize managers
    tor_manager = TorManager()
    browser_manager = BrowserManager()

    try:
        print("🔄 Starting Tor daemon...")
        tor_manager.start_tor()

        print("🌐 Starting Firefox with Tor proxy and stealth mode...")
        browser_manager.start_browser()

        print("🆔 Getting new Tor identity...")
        tor_manager.new_identity()

        # Create browser context with anti-detection measures
        context = browser_manager.create_context()
        page = context.new_page()

        # Set timeouts for dynamic content
        page.set_default_timeout(180000)  # 3 minutes
        page.set_default_navigation_timeout(180000)

        # Clear any previous session data
        print("🧹 Clearing previous session data...")
        browser_manager.clear_session(page)
        time.sleep(2)

        print("💬 Navigating to ChatGPT...")
        page.goto('https://chatgpt.com/', wait_until='domcontentloaded', timeout=120000)
        time.sleep(3)  # Let page fully load

        if ChatGPTInteractor.wait_for_ready(page):
            print("✅ ChatGPT is ready! Sending test prompt...\n")

            # Test prompt
            response = ChatGPTInteractor.send_prompt_final(page, "What is the capital of France?")

            if response:
                print(f"\n🎉 SUCCESS! ChatGPT responded with {len(response)} characters")
                print(f"Response: {response[:300]}...\n")
                print("✅ Tor + ChatGPT automation is WORKING with anti-detection stealth!")
                return True
            else:
                print("❌ Failed to get ChatGPT response")
                return False
        else:
            print("❌ ChatGPT failed to load properly")
            return False

    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        print("\n🧹 Cleaning up...")
        browser_manager.stop_browser()
        tor_manager.stop_tor()

if __name__ == "__main__":
    success = test_tor_chatgpt()
    if success:
        print("\n🎯 MISSION ACCOMPLISHED!")
        print("Your Tor + ChatGPT automation with anti-detection stealth is ready for production use.")
        print("Each test uses a fresh Tor identity and completely cleared session for full anonymity.")
    else:
        print("\n⚠️  Test failed. Possible issues:")
        print("1. ChatGPT security detection (might need to solve CAPTCHA manually)")
        print("2. Tor network latency (responses can take 1-5 minutes)")
        print("3. Network connectivity issues")
        print("Try running the test again or check Tor browser manually for issues.")