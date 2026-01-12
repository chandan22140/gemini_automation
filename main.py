"""
Google Gemini Browser Automation Script (Firefox)

This script automates the Google Gemini website using Selenium with Firefox.
Uses your existing Firefox profile so you stay logged in!

It demonstrates two ways to interact:
1. Single prompt and response
2. Multi-turn conversation (prompt, response, prompt again, response)

Prerequisites:
- Firefox browser installed
- Run: pip install selenium webdriver-manager
"""

import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager


class GeminiAutomation:
    """Automates interaction with Google Gemini website using Firefox."""
    
    # Default Firefox profile path on Windows
    DEFAULT_PROFILE_PATH = os.path.expanduser(
        r"~\AppData\Roaming\Mozilla\Firefox\Profiles"
    )
    
    def __init__(self, headless: bool = False, profile_path: str = None):
        """
        Initialize the browser automation.
        
        Args:
            headless: If True, runs browser without visible window
            profile_path: Path to Firefox profile folder. If None, uses default profile.
        """
        self.driver = None
        self.headless = headless
        self.profile_path = profile_path
        self.gemini_url = "https://gemini.google.com/"
        
    def _find_default_profile(self) -> str:
        """Find the default Firefox profile path."""
        profiles_dir = self.DEFAULT_PROFILE_PATH
        
        if not os.path.exists(profiles_dir):
            print(f"Firefox profiles directory not found: {profiles_dir}")
            return None
        
        # List all profile folders
        profiles = [d for d in os.listdir(profiles_dir) 
                    if os.path.isdir(os.path.join(profiles_dir, d))]
        
        # Look for default-release profile first, then any profile
        for profile in profiles:
            if "default-release" in profile.lower():
                return os.path.join(profiles_dir, profile)
        
        # Fallback to first available profile
        if profiles:
            return os.path.join(profiles_dir, profiles[0])
        
        return None
        
    def start_browser(self) -> None:
        """Start Firefox browser and navigate to Gemini."""
        firefox_options = Options()
        
        if self.headless:
            firefox_options.add_argument("--headless")
        
        # Use existing Firefox profile to stay logged in
        profile_path = self.profile_path or self._find_default_profile()
        
        if profile_path and os.path.exists(profile_path):
            print(f"Using Firefox profile: {profile_path}")
            firefox_options.add_argument("-profile")
            firefox_options.add_argument(profile_path)
        else:
            print("No Firefox profile found. You may need to log in manually.")
        
        # Initialize driver
        service = Service(GeckoDriverManager().install())
        self.driver = webdriver.Firefox(service=service, options=firefox_options)
        self.driver.implicitly_wait(10)
        
        # Maximize window
        self.driver.maximize_window()
        
        print("Opening Gemini...")
        self.driver.get(self.gemini_url)
        
        # Wait for page to load
        time.sleep(3)
        print("Browser started successfully!")
        
    def wait_for_login(self, timeout: int = 120) -> None:
        """
        Wait for user to complete login manually if needed.
        
        Args:
            timeout: Maximum seconds to wait for login
        """
        print("\n" + "=" * 50)
        print("Checking if logged in...")
        print("If you see the Gemini chat, you're already logged in!")
        print("=" * 50 + "\n")
        
        # Wait until the chat input area appears
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 
                    "div[contenteditable='true'], textarea[placeholder*='Enter'], rich-textarea, .ql-editor"))
            )
            print("✓ Chat interface detected. Ready to send prompts!")
        except Exception as e:
            print(f"Timeout waiting for chat interface: {e}")
            
    def send_prompt(self, prompt: str) -> str:
        """
        Send a prompt to Gemini and get the response.
        
        Args:
            prompt: The text prompt to send
            
        Returns:
            The response text from Gemini
        """
        print(f"\nSending prompt: {prompt[:50]}...")
        
        # Find the input area - Gemini uses various selectors
        input_selectors = [
            "div.ql-editor[contenteditable='true']",
            "rich-textarea div[contenteditable='true']",
            "div[contenteditable='true'][aria-label*='prompt']",
            "div[contenteditable='true']",
            "textarea",
        ]
        
        input_element = None
        for selector in input_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for elem in elements:
                    if elem.is_displayed() and elem.is_enabled():
                        input_element = elem
                        break
                if input_element:
                    break
            except:
                continue
        
        if not input_element:
            raise Exception("Could not find the input area. Please check if you're logged in.")
        
        # Clear and type the prompt
        input_element.click()
        time.sleep(0.5)
        input_element.send_keys(prompt)
        time.sleep(0.5)
        
        # Find and click the send button, or press Enter
        send_button_selectors = [
            "button[aria-label*='Send']",
            "button[aria-label*='submit']",
            "button.send-button",
            "mat-icon[fonticon='send']",
            "button[mattooltip*='Send']",
        ]
        
        send_clicked = False
        for selector in send_button_selectors:
            try:
                buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for btn in buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        btn.click()
                        send_clicked = True
                        break
                if send_clicked:
                    break
            except:
                continue
        
        if not send_clicked:
            # Fallback: Press Enter
            input_element.send_keys(Keys.RETURN)
        
        print("Prompt sent! Waiting for response...")
        
        # Wait for response to complete
        response = self._wait_for_response()
        return response
    
    def _wait_for_response(self, timeout: int = 120) -> str:
        """
        Wait for Gemini to finish generating response.
        
        Args:
            timeout: Maximum seconds to wait
            
        Returns:
            The response text (from the actual response, not the thinking section)
        """
        # Wait for the response to start appearing
        time.sleep(2)
        
        # Wait for the streaming to complete by checking if content stops changing
        last_content = ""
        stable_count = 0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            current_content = ""
            
            # Primary selector: Get the actual response from message-content's markdown panel
            # This specifically targets the response text, NOT the thinking section
            try:
                # Find all model response containers
                response_containers = self.driver.find_elements(
                    By.CSS_SELECTOR, 
                    "message-content .markdown-main-panel"
                )
                if response_containers:
                    # Get the last one (most recent response)
                    current_content = response_containers[-1].text
            except:
                pass
            
            # Fallback selector 1: structured-content-container with model-response-text
            if not current_content:
                try:
                    containers = self.driver.find_elements(
                        By.CSS_SELECTOR,
                        "structured-content-container.model-response-text message-content .markdown"
                    )
                    if containers:
                        current_content = containers[-1].text
                except:
                    pass
            
            # Fallback selector 2: Direct markdown panel lookup
            if not current_content:
                try:
                    panels = self.driver.find_elements(
                        By.CSS_SELECTOR,
                        "div.markdown.markdown-main-panel"
                    )
                    if panels:
                        current_content = panels[-1].text
                except:
                    pass
            
            # Check if response is complete (content stopped changing)
            if current_content and current_content == last_content:
                stable_count += 1
                if stable_count >= 3:  # Content stable for 3 checks
                    print("Response received!")
                    return current_content
            else:
                stable_count = 0
                
            last_content = current_content
            time.sleep(1)
        
        return last_content if last_content else "Could not retrieve response"
    
    def close(self) -> None:
        """Close the browser."""
        if self.driver:
            self.driver.quit()
            print("Browser closed.")


def method_1_single_prompt():
    """
    METHOD 1: Single prompt and response.
    Opens Gemini, sends one prompt, gets response, and closes.
    """
    print("\n" + "=" * 60)
    print("METHOD 1: Single Prompt")
    print("=" * 60)
    
    gemini = GeminiAutomation(headless=False)
    
    try:
        # Start browser and navigate to Gemini
        gemini.start_browser()
        print("Browser started.")
        
        # Wait for user to log in if needed
        gemini.wait_for_login()
        
        # Send a single prompt
        prompt = "What is the capital of France? Answer in one sentence."
        response = gemini.send_prompt(prompt)
        
        print("\n" + "-" * 40)
        print(f"PROMPT: {prompt}")
        print(f"\nRESPONSE: {response}")
        print("-" * 40)
    except Exception as e:
        print(f"Error: {str(e)}")
        
    finally:
        input("\nPress Enter to close browser...")
        gemini.close()


def method_2_multi_turn():
    """
    METHOD 2: Multi-turn conversation.
    Opens Gemini, sends first prompt, gets response,
    sends second prompt, gets response, and closes.
    """
    print("\n" + "=" * 60)
    print("METHOD 2: Multi-turn Conversation")
    print("=" * 60)
    
    gemini = GeminiAutomation(headless=False)
    
    try:
        # Start browser and navigate to Gemini
        gemini.start_browser()
        
        # Wait for user to log in if needed
        gemini.wait_for_login()
        
        # First prompt
        prompt1 = """
Let’s go statement by statement.

**A)** True.
At a critical point (∇L = 0), if the Hessian has **at least one positive and one negative eigenvalue**, the point is a **saddle point** (by the second-order test).

**B)** True.
If ( H(\theta^*) ) is **positive definite**, then
[
\Delta\theta = -H^{-1}\nabla L
]
is a **descent direction**, since
[
\nabla L^\top (-H^{-1}\nabla L) < 0.
]

**C)** True.
For ridge regression,
[
L(\beta)=|y-X\beta|_2^2 + \lambda|\beta|_2^2,
]
the Hessian is
[
H(\beta)=2(X^\top X + \lambda I),
]
which is **independent of (\beta)**.

**D)** False.
A strictly convex twice-differentiable function has a Hessian that is **positive definite** (or at least PSD), **not singular for all (\theta)**.

---

### ✅ Correct options: **A, B, C**
In option C is the h always independent of beta?
        """


        print("\n--- Turn 1 ---")
        response1 = gemini.send_prompt(prompt1)
        print(f"PROMPT: {prompt1}")
        print(f"RESPONSE: {response1}")
        
        # Wait a bit before second prompt
        time.sleep(2)
        
        # Second prompt (Gemini should remember context)
        prompt2 = "What is my name and what programming language do I love?"
        print("\n--- Turn 2 ---")
        response2 = gemini.send_prompt(prompt1)
        print(f"PROMPT: {prompt1}")
        print(f"RESPONSE: {response2}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        
    finally:
        input("\nPress Enter to close browser...")
        gemini.close()


def list_firefox_profiles():
    """List available Firefox profiles."""
    profiles_dir = os.path.expanduser(r"~\AppData\Roaming\Mozilla\Firefox\Profiles")
    
    print("\n" + "=" * 50)
    print("Available Firefox Profiles:")
    print("=" * 50)
    
    if not os.path.exists(profiles_dir):
        print(f"Profiles directory not found: {profiles_dir}")
        return
    
    profiles = [d for d in os.listdir(profiles_dir) 
                if os.path.isdir(os.path.join(profiles_dir, d))]
    
    for i, profile in enumerate(profiles, 1):
        full_path = os.path.join(profiles_dir, profile)
        print(f"{i}. {profile}")
        print(f"   Path: {full_path}")
    
    print()


def main():
    """Main function to run the automation."""
    print("=" * 60)
    print("Google Gemini Browser Automation (Firefox)")
    print("=" * 60)
    print("\nSelect an option:")
    print("1. Single prompt (one prompt, one response)")
    print("2. Multi-turn conversation (two prompts, context maintained)")
    print("3. List Firefox profiles")
    print("4. Exit")
    
    choice = input("\nEnter your choice (1/2/3/4): ").strip()
    
    if choice == "1":
        method_1_single_prompt()
    elif choice == "2":
        method_2_multi_turn()
    elif choice == "3":
        list_firefox_profiles()
    elif choice == "4":
        print("Goodbye!")
    else:
        print("Invalid choice. Please run again.")


if __name__ == "__main__":
    main()
