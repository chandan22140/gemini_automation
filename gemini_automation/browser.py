"""
Gemini Browser Automation Class
Uses Selenium with Firefox to interact with Google Gemini.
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
    
    DEFAULT_PROFILE_PATH = os.path.expanduser(
        r"~\AppData\Roaming\Mozilla\Firefox\Profiles"
    )
    
    def __init__(self, headless: bool = False, profile_path: str = None):
        self.driver = None
        self.headless = headless
        self.profile_path = profile_path
        self.gemini_url = "https://gemini.google.com/"
        
    def _find_default_profile(self) -> str:
        """Find the default Firefox profile path."""
        profiles_dir = self.DEFAULT_PROFILE_PATH
        
        if not os.path.exists(profiles_dir):
            return None
        
        profiles = [d for d in os.listdir(profiles_dir) 
                    if os.path.isdir(os.path.join(profiles_dir, d))]
        
        for profile in profiles:
            if "default-release" in profile.lower():
                return os.path.join(profiles_dir, profile)
        
        if profiles:
            return os.path.join(profiles_dir, profiles[0])
        
        return None
        
    def start_browser(self) -> None:
        """Start Firefox browser and navigate to Gemini."""
        firefox_options = Options()
        
        if self.headless:
            firefox_options.add_argument("--headless")
        
        profile_path = self.profile_path or self._find_default_profile()
        
        if profile_path and os.path.exists(profile_path):
            print(f"Using Firefox profile: {profile_path}")
            firefox_options.add_argument("-profile")
            firefox_options.add_argument(profile_path)
        else:
            print("No Firefox profile found. You may need to log in manually.")
        
        service = Service(GeckoDriverManager().install())
        self.driver = webdriver.Firefox(service=service, options=firefox_options)
        self.driver.implicitly_wait(10)
        self.driver.maximize_window()
        
        print("Opening Gemini...")
        self.driver.get(self.gemini_url)
        time.sleep(3)
        print("Browser started successfully!")
        
    def wait_for_login(self, timeout: int = 120) -> None:
        """Wait for user to complete login if needed."""
        print("\nChecking if logged in...")
        
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 
                    "div[contenteditable='true'], textarea[placeholder*='Enter'], rich-textarea, .ql-editor"))
            )
            print("✓ Chat interface detected. Ready!")
        except Exception as e:
            print(f"Timeout waiting for chat interface: {e}")

    def start_new_chat(self) -> None:
        """Start a new chat session by clicking 'New chat' button."""
        try:
            new_chat_selectors = [
                "button[aria-label*='New chat']",
                "a[href='/app']",
                "button[data-test-id='new-chat']",
                "[aria-label*='new chat']",
            ]
            
            for selector in new_chat_selectors:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for btn in buttons:
                        if btn.is_displayed():
                            btn.click()
                            time.sleep(2)
                            print("  Started new chat")
                            return
                except:
                    continue
            
            # Fallback: navigate to base URL
            self.driver.get(self.gemini_url)
            time.sleep(3)
            print("  Started new chat (via URL)")
            
        except Exception as e:
            print(f"  Warning: Could not start new chat: {e}")
            
    def send_prompt(self, prompt: str) -> str:
        """Send a prompt to Gemini and get the response."""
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
            raise Exception("Could not find the input area.")
        
        # Clear and type the prompt
        input_element.click()
        time.sleep(0.5)
        input_element.send_keys(prompt)
        time.sleep(0.5)
        
        # Find and click send button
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
            input_element.send_keys(Keys.RETURN)
        
        response = self._wait_for_response()
        return response
    
    def _wait_for_response(self, timeout: int = 180) -> str:
        """Wait for Gemini to finish generating response."""
        time.sleep(3)
        
        last_content = ""
        stable_count = 0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            current_content = ""
            
            # Get response from markdown panel
            try:
                response_containers = self.driver.find_elements(
                    By.CSS_SELECTOR, 
                    "message-content .markdown-main-panel"
                )
                if response_containers:
                    current_content = response_containers[-1].text
            except:
                pass
            
            # Fallback selectors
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
            
            # Check if response is complete
            if current_content and current_content == last_content:
                stable_count += 1
                if stable_count >= 3:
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
