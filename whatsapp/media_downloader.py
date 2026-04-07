"""
Media Downloader: Downloads voice notes from WhatsApp Web.
Uses hover to reveal the three‑dot menu, then clicks "Download". Fallback to right‑click on play button.
"""
import time
import os
from pathlib import Path
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
    StaleElementReferenceException
)

from utils.logger import setup_logger

logger = setup_logger(__name__)


class MediaDownloader:
    def __init__(self):
        self.download_dir = Path(__file__).parent.parent / "temp_audio"
        self.download_dir.mkdir(exist_ok=True)

    def _find_three_dot_button(self, message_element):
        try:
            return message_element.find_element(By.XPATH, ".//div[@data-testid='more-actions']")
        except NoSuchElementException:
            pass
        try:
            return message_element.find_element(By.XPATH, ".//button[contains(@aria-label, 'More') or contains(@aria-label, 'Message actions')]")
        except NoSuchElementException:
            pass
        try:
            return message_element.find_element(By.XPATH, ".//button")
        except NoSuchElementException:
            pass
        return None

    def _find_play_button(self, message_element):
        try:
            return message_element.find_element(By.XPATH, ".//button[@aria-label='Play']")
        except NoSuchElementException:
            pass
        try:
            return message_element.find_element(By.XPATH, ".//button[contains(@aria-label, 'Play')]")
        except NoSuchElementException:
            pass
        try:
            return message_element.find_element(By.XPATH, ".//button[@data-testid='play']")
        except NoSuchElementException:
            pass
        try:
            return message_element.find_element(By.XPATH, ".//div[contains(@class, 'voice')]//button")
        except NoSuchElementException:
            pass
        return None

    def _click_element_safely(self, element, driver):
        """Try to click an element, scrolling into view and using ActionChains."""
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.5)
        try:
            element.click()
            return True
        except ElementClickInterceptedException:
            actions = ActionChains(driver)
            actions.move_to_element(element).click().perform()
            return True
        except Exception:
            return False

    def _hover_message(self, driver, element):
        actions = ActionChains(driver)
        actions.move_to_element(element).perform()
        time.sleep(0.5)

    def _log_menu_html(self, menu, driver):
        """Save the menu HTML to a file for debugging."""
        try:
            html = menu.get_attribute("outerHTML")
            file_path = Path(__file__).parent.parent / "menu_debug.html"
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(html)
            logger.info(f"Menu HTML saved to {file_path}")
        except Exception as e:
            logger.error(f"Could not save menu HTML: {e}")

    def _click_download_from_menu(self, driver, menu):
        """Try multiple strategies to click the Download option."""
        # Wait a moment for the menu to stabilise
        time.sleep(0.5)

        # Strategy 1: case‑insensitive text match (any element containing "download")
        try:
            option = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, ".//*[contains(translate(text(), 'DOWNLOAD', 'download'), 'download')]"))
            )
            option.click()
            logger.debug("Clicked download option by text (case‑insensitive).")
            return True
        except TimeoutException:
            pass

        # Strategy 2: aria-label="Download"
        try:
            option = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.XPATH, ".//*[@aria-label='Download']"))
            )
            option.click()
            logger.debug("Clicked download option by aria-label.")
            return True
        except Exception:
            pass

        # Strategy 3: role="menuitem" and contains text "Download"
        try:
            option = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.XPATH, ".//div[@role='menuitem'][contains(., 'Download')]"))
            )
            option.click()
            logger.debug("Clicked download option by role menuitem.")
            return True
        except Exception:
            pass

        # Strategy 4: try known text labels (English & Urdu)
        labels = ["Download", "Save", "Save as", "Save to device", "Save to downloads", "ڈاؤن لوڈ", "محفوظ کریں"]
        for label in labels:
            try:
                option = WebDriverWait(driver, 1).until(
                    EC.element_to_be_clickable((By.XPATH, f".//*[contains(text(), '{label}')]"))
                )
                option.click()
                logger.debug(f"Clicked option with text '{label}'.")
                return True
            except:
                continue

        # Strategy 5: fallback – click the first menu item (if any)
        try:
            items = menu.find_elements(By.XPATH, ".//*[@role='menuitem']")
            if items:
                items[0].click()
                logger.warning("Clicked first menu item as fallback.")
                return True
        except:
            pass

        # If all fail, save the menu HTML for debugging
        self._log_menu_html(menu, driver)
        return False

    def _wait_for_menu(self, driver, timeout=5):
        selectors = [
            "//div[@role='menu']",
            "//div[contains(@class, 'menu')]",
            "//div[contains(@class, 'context-menu')]",
            "//div[contains(@class, 'dropdown')]"
        ]
        for selector in selectors:
            try:
                menu = WebDriverWait(driver, timeout).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                logger.debug(f"Menu found using selector: {selector}")
                return menu
            except TimeoutException:
                continue
        return None

    def _wait_for_download(self, timeout=30):
        before = set(os.listdir(self.download_dir))
        start = time.time()
        downloaded = None
        while time.time() - start < timeout:
            after = set(os.listdir(self.download_dir))
            new_files = after - before
            for f in new_files:
                if not f.endswith('.crdownload') and not f.endswith('.tmp'):
                    downloaded = f
                    break
            if downloaded:
                break
            time.sleep(1)
        if not downloaded:
            logger.error("Download did not complete within timeout.")
            return None
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        original_path = self.download_dir / downloaded
        new_name = f"voice_{timestamp}.ogg"
        new_path = original_path.with_name(new_name)
        try:
            os.rename(original_path, new_path)
            logger.debug(f"Renamed to {new_name}")
            return str(new_path)
        except Exception as e:
            logger.error(f"Rename failed: {e}")
            return str(original_path)

    def download_voice_message(self, driver, message_element, data_id=None):
        element = message_element
        logger.debug("Attempting to download voice message...")

        # --- Strategy 1: Three‑dot menu ---
        try:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            time.sleep(0.5)
            self._hover_message(driver, element)
            three_dot = self._find_three_dot_button(element)
            if three_dot:
                if self._click_element_safely(three_dot, driver):
                    logger.debug("Clicked three‑dot menu.")
                    time.sleep(0.5)  # allow menu to appear
                    menu = self._wait_for_menu(driver)
                    if menu and self._click_download_from_menu(driver, menu):
                        return self._wait_for_download()
                    else:
                        logger.warning("Could not find download option in three‑dot menu.")
                else:
                    logger.warning("Could not click three‑dot button.")
            else:
                logger.warning("Three‑dot button not found.")
        except Exception as e:
            logger.warning(f"Three‑dot approach failed: {e}")

        # --- Strategy 2: Right‑click on play button ---
        try:
            logger.debug("Falling back to right‑click on play button.")
            play_button = self._find_play_button(element)
            if play_button:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", play_button)
                time.sleep(0.5)
                actions = ActionChains(driver)
                actions.move_to_element(play_button).context_click().perform()
                logger.debug("Right‑clicked on play button.")
                time.sleep(0.5)
                menu = self._wait_for_menu(driver)
                if menu and self._click_download_from_menu(driver, menu):
                    return self._wait_for_download()
                else:
                    logger.warning("Could not find download option in right‑click menu.")
            else:
                logger.warning("Play button not found.")
        except Exception as e:
            logger.error(f"Right‑click approach failed: {e}")

        # --- Strategy 3: Direct download icon ---
        try:
            download_icon = element.find_element(By.XPATH, ".//button[@aria-label='Download']")
            if self._click_element_safely(download_icon, driver):
                logger.debug("Clicked direct download icon.")
                return self._wait_for_download()
        except NoSuchElementException:
            pass

        logger.error("All download strategies failed.")
        return None