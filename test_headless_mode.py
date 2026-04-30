#!/usr/bin/env python3
"""
Test headless mode parameter functionality.

Demonstrates:
1. Starting session with headless=True (default, hidden browser)
2. Starting session with headless=False (visible browser for debugging)
"""

import time
from chatgpt import ChatGPT


def test_headless_mode():
    """Test headless mode parameter."""
    
    print("=" * 60)
    print("Test 1: Headless Mode (default, hidden browser)")
    print("=" * 60)
    print("Starting ChatGPT with headless=True (browser hidden)...")
    
    chain_headless = ChatGPT()
    
    try:
        # Start session with headless=True (default)
        chain_headless.start_session(fresh_identity=True, headless=True)
        print("✅ Session started in headless mode")
        print(f"Session opened: {chain_headless.session_opened}")
        print(f"Page exists: {chain_headless.page is not None}")
        
        # Give it a moment
        time.sleep(1)
        
        # Close it
        chain_headless.close_session(stop_tor=False)
        print("✅ Headless session closed")
        
    except Exception as e:
        print(f"❌ Headless test failed: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("Test 2: Non-Headless Mode (visible browser for debugging)")
    print("=" * 60)
    print("Starting ChatGPT with headless=False (browser visible)...")
    print("⏳ This will open a visible Firefox window. Keep it open for 3 seconds...")
    
    chain_visible = ChatGPT()
    
    try:
        # Start session with headless=False (visible)
        chain_visible.start_session(fresh_identity=True, headless=False)
        print("✅ Session started in visible mode")
        print(f"Session opened: {chain_visible.session_opened}")
        print(f"Page exists: {chain_visible.page is not None}")
        
        # Keep visible for 3 seconds so user can see it
        print("⏳ Browser window is open for 3 seconds...")
        time.sleep(3)
        
        # Close it
        chain_visible.close_session(stop_tor=False)
        print("✅ Visible session closed")
        
    except Exception as e:
        print(f"⚠️ Visible mode test skipped or failed: {e}")
        print("(This is normal if you don't want to see the browser window)")
        return False
    
    print("\n" + "=" * 60)
    print("Test 3: Default behavior (headless=True by default)")
    print("=" * 60)
    
    chain_default = ChatGPT()
    
    try:
        # Start session without specifying headless (defaults to True)
        chain_default.start_session(fresh_identity=True)
        print("✅ Session started with default parameters (headless=True)")
        print(f"Session opened: {chain_default.session_opened}")
        
        # Close it
        chain_default.close_session(stop_tor=False)
        print("✅ Session closed")
        
    except Exception as e:
        print(f"❌ Default test failed: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ ALL HEADLESS TESTS COMPLETED!")
    print("=" * 60)
    print("\nUsage:")
    print("  chain.start_session(headless=True)   # Hidden browser (production)")
    print("  chain.start_session(headless=False)  # Visible browser (debugging)")
    print("  chain.start_session()                # Default: headless=True")
    
    return True


if __name__ == "__main__":
    success = test_headless_mode()
    exit(0 if success else 1)
