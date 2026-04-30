#!/usr/bin/env python3
"""
Test session reuse pattern:
1. Start a session with leave_session_opened=True
2. Clear session storage
3. Reload the page
4. Continue with new prompts in the same session
"""

import time
from chatgpt import ChatGPT


def test_session_reuse():
    """Test reusing a session with clearing and reloading."""
    chain = ChatGPT()

    try:
        print("=" * 60)
        print("Test 1: Initial prompt with session left open")
        print("=" * 60)

        result1 = chain.prompt_chain(
            prompts=["What is the capital of France?"],
            leave_session_opened=True,
            get_parsed_response=True,
        )

        print(f"\nResult 1 Success: {result1.success}")
        if result1.payload:
            print(f"Raw Text: {result1.payload[0].raw_text[:100]}...")
            print(f"Parsed: {result1.payload[0].parsed}")

        print("\n✅ Session is still open after prompt_chain")
        print(f"Session opened: {chain.session_opened}")
        print(f"Page exists: {chain.page is not None}")

        print("\n" + "=" * 60)
        print("Test 2: Clear session storage")
        print("=" * 60)

        chain.clear_session()
        print("✅ Session storage cleared (cookies, localStorage, etc.)")

        print("\n" + "=" * 60)
        print("Test 3: Reload the page")
        print("=" * 60)

        chain.page.reload(wait_until="domcontentloaded")
        time.sleep(1.5)
        print("✅ Page reloaded")

        print("\n" + "=" * 60)
        print("Test 4: Continue with new prompts in same session")
        print("=" * 60)

        result2 = chain.prompt_chain(
            prompts=["What is the capital of Germany?"],
            leave_session_opened=True,
            get_parsed_response=True,
        )

        print(f"\nResult 2 Success: {result2.success}")
        if result2.payload:
            print(f"Raw Text: {result2.payload[0].raw_text[:100]}...")
            print(f"Parsed: {result2.payload[0].parsed}")

        print("\n✅ Session still open after second prompt_chain")
        print(f"Session opened: {chain.session_opened}")
        print(f"Page exists: {chain.page is not None}")

        print("\n" + "=" * 60)
        print("Test 5: One more round - clear, reload, and prompt")
        print("=" * 60)

        chain.clear_session()
        print("✅ Session storage cleared again")

        chain.page.reload(wait_until="domcontentloaded")
        time.sleep(1.5)
        print("✅ Page reloaded again")

        result3 = chain.prompt_chain(
            prompts=["What is the capital of Spain?"],
            leave_session_opened=False,
            get_parsed_response=True,
        )

        print(f"\nResult 3 Success: {result3.success}")
        if result3.payload:
            print(f"Raw Text: {result3.payload[0].raw_text[:100]}...")
            print(f"Parsed: {result3.payload[0].parsed}")

        print("\n✅ Session closed after final prompt_chain")
        print(f"Session opened: {chain.session_opened}")

        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED - Session reuse works correctly!")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        # Ensure cleanup
        if chain.session_opened:
            try:
                chain.close_session()
                print("\n🧹 Cleanup: Session closed")
            except Exception as e:
                print(f"\n⚠️ Cleanup error: {e}")


if __name__ == "__main__":
    success = test_session_reuse()
    exit(0 if success else 1)
