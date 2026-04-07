"""
Message Parser: Extract text, detect voice, get sender name, etc.
"""
import time
import hashlib
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import NoSuchElementException
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MessageParser:
    """Parse WhatsApp message elements."""

    def get_message_text(self, message_element: WebElement) -> str:
        """Extract the text content of a message."""
        selectors = [
            ".//div[@data-testid='conversation-message-text']",
            ".//span[@class='selectable-text']",
            ".//div[contains(@class, 'message-text')]",
            ".//span[contains(@class, 'selectable-text')]",
            ".//div[contains(@class, '_amjv')]"
        ]
        for selector in selectors:
            try:
                text_elem = message_element.find_element(By.XPATH, selector)
                text = text_elem.text.strip()
                if text:
                    return text
            except NoSuchElementException:
                continue
        try:
            full_text = message_element.text.strip()
            if full_text:
                return full_text
        except:
            pass
        return ""

    def is_voice_message(self, message_element: WebElement) -> bool:
        """Determine if the message is a voice note."""
        try:
            message_element.find_element(By.XPATH, ".//div[@data-testid='voice-note']")
            logger.debug("Voice detected: data-testid='voice-note'")
            return True
        except NoSuchElementException:
            pass
        try:
            message_element.find_element(By.XPATH, ".//audio")
            logger.debug("Voice detected: <audio> tag")
            return True
        except NoSuchElementException:
            pass
        try:
            message_element.find_element(By.XPATH, ".//button[@aria-label='Play']")
            logger.debug("Voice detected: play button")
            return True
        except NoSuchElementException:
            pass
        try:
            message_element.find_element(By.XPATH, ".//button[contains(@aria-label, 'Play')]")
            logger.debug("Voice detected: button with Play")
            return True
        except NoSuchElementException:
            pass
        try:
            message_element.find_element(By.XPATH, ".//div[contains(@class, 'waveform')]")
            logger.debug("Voice detected: waveform")
            return True
        except NoSuchElementException:
            pass
        try:
            message_element.find_element(By.XPATH, ".//div[contains(@class, 'voice')]")
            logger.debug("Voice detected: class containing 'voice'")
            return True
        except NoSuchElementException:
            pass
        return False

    def get_data_id(self, message_element: WebElement) -> str:
        try:
            return message_element.get_attribute("data-id") or ""
        except:
            return ""

    def get_message_id(self, message_element: WebElement) -> str:
        data_id = self.get_data_id(message_element)
        if data_id:
            return data_id
        text = self.get_message_text(message_element)
        try:
            outer = message_element.get_attribute("outerHTML")
            content = f"{text}_{outer[:500]}"
            return hashlib.md5(content.encode()).hexdigest()
        except:
            return f"msg_{hash(message_element)}"

    def locate_by_data_id(self, driver, data_id: str) -> WebElement:
        xpath = f"//div[@data-id='{data_id}']"
        return driver.find_element(By.XPATH, xpath)

    def get_sender_name(self, message_element: WebElement) -> str:
        """
        Extract the sender's name from the message element.
        For incoming messages, the name is often in a span with dir='auto'.
        """
        try:
            # For incoming messages, the sender name is in a span with dir="auto"
            name_elem = message_element.find_element(By.XPATH, ".//span[@dir='auto'][1]")
            return name_elem.text.strip()
        except NoSuchElementException:
            pass

        # Try to get from aria-label (e.g., "Message from Ali")
        try:
            aria_label = message_element.get_attribute("aria-label")
            if aria_label and "from" in aria_label.lower():
                parts = aria_label.split("from")
                if len(parts) > 1:
                    return parts[1].strip()
        except:
            pass

        # Fallback: try to get any span with text (may be the name for outgoing messages)
        try:
            spans = message_element.find_elements(By.XPATH, ".//span")
            for span in spans:
                text = span.text.strip()
                if text and len(text) < 30 and not any(c.isdigit() for c in text):
                    # Likely a name (short, no digits)
                    return text
        except:
            pass

        # Last resort
        return "Unknown"