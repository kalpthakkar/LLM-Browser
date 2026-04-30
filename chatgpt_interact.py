import time
import random

class ChatGPTInteractor:
    """
    Handles interaction with ChatGPT via Playwright.
    """
    
    @staticmethod
    def wait_for_ready(page, timeout=60000):
        """
        Wait for ChatGPT to be fully loaded and ready.
        
        :param page: Playwright page object
        :param timeout: Maximum time to wait (ms)
        """
        try:
            print("Checking page title and URL...")
            title = page.title()
            url = page.url
            print(f"Page title: '{title}', URL: {url}")
            
            # Check if we got redirected (might need login)
            if "login" in url.lower() or "auth" in url.lower():
                print("⚠️  Redirected to login page. ChatGPT requires authentication.")
                return False
            
            # Try to find textarea with different selectors
            selectors = [
                'textarea[data-id="prompt-textarea"]',
                'textarea[placeholder*="Ask"]',
                'textarea[placeholder*="Message"]',
                'textarea',
                '[role="textbox"]',
                '.textarea',
                '#prompt-textarea'
            ]
            
            print("Looking for textarea with multiple selectors...")
            for selector in selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible(timeout=5000):
                        print(f"✅ Found textarea with selector: {selector}")
                        break
                except:
                    continue
            else:
                print("❌ No textarea found with any selector")
                # Take screenshot for debugging
                try:
                    page.screenshot(path="chatgpt_debug.png")
                    print("📸 Screenshot saved as chatgpt_debug.png")
                except:
                    pass
                
                # Print page content for debugging
                try:
                    content = page.content()
                    print(f"Page content length: {len(content)}")
                    # Look for common ChatGPT elements
                    if "chatgpt" in content.lower():
                        print("✅ Found 'chatgpt' in page content")
                    if "textarea" in content.lower():
                        print("✅ Found 'textarea' in page content")
                    else:
                        print("❌ No 'textarea' found in page content")
                except:
                    pass
                
                return False
            
            print("Waiting for network to be idle...")
            page.wait_for_load_state('networkidle', timeout=timeout)
            
            print("ChatGPT appears to be ready for interaction.")
            return True
            
        except Exception as e:
            print(f"❌ Error waiting for ChatGPT ready: {e}")
            return False
    
    @staticmethod
    def send_prompt_final(page, prompt_text, timeout=180000):
        """
        Send a prompt with anti-detection measures and proper timing.
        
        :param page: Playwright page object
        :param prompt_text: The prompt to send
        :param timeout: Maximum time to wait for response (ms)
        :return: The response text if successful, None otherwise
        """
        try:
            print(f"📝 Sending prompt: '{prompt_text}'")
            
            # Add delay to avoid detection (mimic human behavior)
            time.sleep(random.uniform(2, 4))
            
            # Find textarea with multiple selectors
            textarea_selectors = [
                'textarea[data-id="prompt-textarea"]',
                'textarea[placeholder*="Ask"]',
                'textarea[placeholder*="Message"]',
                '[role="textbox"]',
                'textarea'
            ]
            
            textarea = None
            for selector in textarea_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible(timeout=5000):
                        textarea = element
                        print(f"✅ Found textarea with selector: {selector}")
                        break
                except:
                    continue
            
            if not textarea:
                print("❌ Could not find textarea")
                return None
            
            # Click textarea with delay
            textarea.click()
            time.sleep(random.uniform(0.3, 0.8))
            
            # Type prompt with human-like speed
            textarea.type(prompt_text, delay=random.uniform(10, 50))
            print("✅ Prompt typed.")
            
            # Wait before sending (human-like behavior)
            time.sleep(random.uniform(1, 2))
            
            # Find and click send button
            send_button = None
            button_selectors = [
                'button[data-testid="fruitjuice-send-button"]',
                'button[aria-label="Send prompt"]',
                'button[aria-label*="Send"]',
                'button[type="submit"]'
            ]
            
            for selector in button_selectors:
                try:
                    button = page.locator(selector).first
                    if button.is_visible(timeout=2000):
                        send_button = button
                        print(f"✅ Found send button: {selector}")
                        break
                except:
                    continue
            
            if send_button:
                print("📤 Clicking send button...")
                send_button.click()
            else:
                print("⚠️  Send button not found, using Enter key...")
                textarea.press('Enter')
            
            # Wait for response to appear
            print("⏳ Waiting for response...")
            time.sleep(3)  # Let response start loading
            
            # Wait for assistant message element
            try:
                page.wait_for_selector('div[data-message-author-role="assistant"]', timeout=60000)
                print("✅ Assistant response detected")
            except:
                print("❌ No response detected")
                return None
            
            # Poll for response content with extended timeout for Tor
            print("⏳ Polling for full response (this may take 1-5 minutes over Tor)...")
            max_poll_time = 300  # 5 minutes for Tor latency
            start_time = time.time()
            last_response_length = 0
            no_change_count = 0
            
            while time.time() - start_time < max_poll_time:
                try:
                    response = ChatGPTInteractor.poll_response_content(page)
                    
                    if response:
                        current_length = len(response.strip())
                        
                        # Check if response is growing (streaming in progress)
                        if current_length > last_response_length:
                            last_response_length = current_length
                            no_change_count = 0
                            elapsed = int(time.time() - start_time)
                            print(f"⏳ Response growing... ({current_length} chars, {elapsed}s elapsed)")
                        else:
                            no_change_count += 1
                        
                        # If response is substantial and hasn't changed for 10 seconds, it's done
                        if current_length > 20 and no_change_count >= 3:
                            print(f"🎉 SUCCESS! Response complete: {response[:100]}...")
                            return response
                    
                    # Check for loading indicators
                    has_loading = page.locator('[class*="loading"]').count() > 0
                    has_streaming = page.locator('.result-streaming').count() > 0
                    
                    if not has_loading and not has_streaming and last_response_length > 20:
                        final_response = ChatGPTInteractor.poll_response_content(page)
                        if final_response and len(final_response.strip()) > 20:
                            print(f"🎉 SUCCESS! Response: {final_response[:100]}...")
                            return final_response
                    
                    # Wait before next poll
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"⚠️  Poll error: {e}")
                    time.sleep(2)
            
            # Final attempt after timeout
            final_response = ChatGPTInteractor.poll_response_content(page)
            if final_response and len(final_response.strip()) > 20:
                print(f"🎉 SUCCESS! Final response: {final_response[:100]}...")
                return final_response
            
            print("❌ Response polling timeout exceeded")
            return None
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def wait_for_response_completion(page, max_wait=120):
        """
        Wait for ChatGPT response to complete loading.
        
        :param page: Playwright page object
        :param max_wait: Maximum seconds to wait
        """
        print("Waiting for response completion...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                # Check for loading indicators
                loading_selectors = [
                    '[class*="loading"]',
                    '[class*="typing"]',
                    '[class*="generating"]',
                    'div[data-testid*="loading"]',
                    '.result-streaming'
                ]
                
                loading_found = False
                for selector in loading_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            loading_found = True
                            break
                    except:
                        continue
                
                if not loading_found:
                    # Check if we have actual response content
                    messages = page.locator('div[data-message-author-role="assistant"]')
                    if messages.count() > 0:
                        last_message = messages.nth(messages.count() - 1)
                        text = last_message.text_content()
                        if text and len(text.strip()) > 10:  # Substantial content
                            print("✅ Response appears complete")
                            return True
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                print(f"Error checking response completion: {e}")
                time.sleep(1)
        
        print("⚠️  Response completion timeout reached")
        return False
    
    @staticmethod
    def poll_response_content(page):
        """
        Poll for response content from the last assistant message.
        
        :param page: Playwright page object
        :return: The response text or None
        """
        try:
            # Get all assistant messages and find the last one
            messages = page.locator('div[data-message-author-role="assistant"]')
            count = messages.count()
            
            if count > 0:
                last_message = messages.nth(count - 1)
                
                # Try the most reliable extraction method first
                try:
                    # Use JavaScript to get all text content from the element
                    text = page.evaluate("""
                        (element) => {
                            // Get all text nodes
                            const textNodes = [];
                            const walk = (node) => {
                                if (node.nodeType === Node.TEXT_NODE) {
                                    const text = node.textContent.trim();
                                    if (text) textNodes.push(text);
                                }
                                for (const child of node.childNodes) {
                                    walk(child);
                                }
                            };
                            walk(element);
                            return textNodes.join(' ').trim();
                        }
                    """, last_message.element_handle())
                    
                    if text and len(text) > 5:
                        return text
                        
                except Exception as e:
                    print(f"JavaScript extraction failed: {e}")
                
                # Fallback: try standard methods
                try:
                    text = last_message.text_content()
                    if text and text.strip():
                        return text.strip()
                except:
                    pass
                
                # Last resort: look for common content selectors within the message
                content_selectors = [
                    'p', 'span', 'div',
                    '[class*="content"]',
                    '[class*="message"]',
                    '[data-message-text]'
                ]
                
                for selector in content_selectors:
                    try:
                        content_elements = last_message.locator(selector)
                        if content_elements.count() > 0:
                            all_text = []
                            for i in range(min(content_elements.count(), 10)):
                                element_text = content_elements.nth(i).text_content()
                                if element_text and element_text.strip():
                                    all_text.append(element_text.strip())
                            
                            if all_text:
                                return ' '.join(all_text)
                    except:
                        continue
            
            return None
            
        except Exception as e:
            print(f"Error polling response content: {e}")
            return None
    
    @staticmethod
    def check_ip_identity(page):
        """
        Visit a site to verify current IP (useful for checking Tor identity).
        
        :param page: Playwright page object
        :return: Dictionary with IP info or None
        """
        try:
            print("Checking current IP identity...")
            page.goto('https://httpbin.org/ip', wait_until='networkidle', timeout=30000)
            
            # Extract IP from response
            ip_text = page.text_content()
            print(f"Current IP info: {ip_text}")
            return ip_text
        except Exception as e:
            print(f"Error checking IP: {e}")
            return None
