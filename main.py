"""
Main entry point for the AI WhatsApp HR Bot.
Initializes the Selenium WebDriver, opens WhatsApp Web, handles QR login,
and starts the message listener for a specific chat.
"""
import sys
from pathlib import Path
import logging

sys.path.insert(0, str(Path(__file__).parent))

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from utils.logger import setup_logger
from whatsapp.whatsapp_listener import WhatsAppListener

logger = setup_logger(__name__)

class WhatsAppBot:
    """Handles WhatsApp Web automation and runs the message listener."""

    def __init__(self, chat_name: str):
        self.chat_name = chat_name
        self.driver = None

    def _setup_driver(self) -> webdriver.Chrome:
        """Configure and return Chrome WebDriver with download settings."""
        try:
            temp_audio_dir = Path(__file__).parent / "temp_audio"
            temp_audio_dir.mkdir(exist_ok=True)

            options = webdriver.ChromeOptions()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1280,720")
            # Persist session to avoid re-scanning QR each time
            user_data_dir = Path(__file__).parent / "chrome_user_data"
            options.add_argument(f"--user-data-dir={user_data_dir}")

            # Configure automatic download
            prefs = {
                "download.default_directory": str(temp_audio_dir.absolute()),
                "download.prompt_for_download": False,
                "download.directory_upgrade": True,
                "safebrowsing.enabled": True,
            }
            options.add_experimental_option("prefs", prefs)

            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            return driver
        except Exception as e:
            logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise

    def login_to_whatsapp(self, timeout: int = 300) -> bool:
        """
        Navigate to WhatsApp Web and wait for successful login.
        Uses multiple reliable selectors to detect that the UI is fully loaded.
        """
        try:
            logger.info("Initializing Chrome WebDriver...")
            self.driver = self._setup_driver()
            logger.info("Opening WhatsApp Web...")
            self.driver.get("https://web.whatsapp.com")

            # Optional: wait for QR code (just for user feedback)
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//canvas[@aria-label='QR code']"))
                )
                logger.info("QR code is visible. Please scan it with your WhatsApp mobile app.")
            except Exception:
                logger.info("QR code not detected. Possibly already logged in from previous session.")

            # Wait for any of the reliable post-login elements
            logger.info(f"Waiting up to {timeout} seconds for WhatsApp to finish loading...")
            wait = WebDriverWait(self.driver, timeout)

            # List of selectors (XPath) that appear ONLY after login
            selectors = [
                "//div[@id='pane-side']",  # Chat list panel
                "//div[@contenteditable='true'][@data-tab='3']",  # Message input field
            ]

            found = False
            for selector in selectors:
                try:
                    wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                    logger.info(f"Login detected using selector: {selector}")
                    found = True
                    break
                except Exception:
                    continue

            if found:
                logger.info("WhatsApp successfully logged in")
                return True
            else:
                logger.error("Timeout: No post-login element found. Login might have failed.")
                return False

        except Exception as e:
            logger.error(f"Error during WhatsApp login: {e}")
            return False

    def run(self):
        """Main loop: start the listener after login."""
        try:
            if self.login_to_whatsapp():
                # Start the listener for the specified chat
                listener = WhatsAppListener(self.driver, self.chat_name)
                listener.listen()
        except KeyboardInterrupt:
            logger.info("Shutting down bot...")
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed.")


if __name__ == "__main__":
    # Change to the exact name of the chat you want to monitor
    CHAT_NAME = "HR"
    bot = WhatsAppBot(CHAT_NAME)
    bot.run()