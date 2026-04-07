"""
WhatsApp Listener: Monitors a specific chat for new messages and processes them.
Detects text and voice messages, downloads voice notes, converts them to WAV,
transcribes them, cleans the text, runs AI parser (extracts any fields),
stores data in Google Sheets (dynamic columns), handles queries, and manages user memory.
"""
import time
import traceback
from datetime import date, datetime
from pathlib import Path
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
    NoSuchElementException,
)
from utils.logger import setup_logger
from .message_parser import MessageParser
from .media_downloader import MediaDownloader
from speech.audio_converter import AudioConverter
from speech.whisper_model import transcribe_audio
from utils.text_cleaner import TextCleaner
from utils.text_validator import TextValidator
from nlp.ai_parser import parse_with_ai
from nlp.message_classifier import MessageClassifier
from nlp.query_handler import QueryHandler
from database.sheet_manager import SheetManager
from memory.memory_handler import MemoryHandler
from memory.candidate_memory import CandidateMemory
from memory.conversation_state import ConversationState
from utils.supervisor_assigner import assign_supervisor

logger = setup_logger(__name__)


class WhatsAppListener:
    def __init__(self, driver, chat_name: str, poll_interval: float = 3.0):
        self.driver = driver
        self.chat_name = chat_name
        self.poll_interval = poll_interval
        self.parser = MessageParser()
        self.downloader = MediaDownloader()
        self.processed_ids = set()
        self._debug_printed = False
        self._sheet_manager = None

        # Memory systems
        self.memory = MemoryHandler()
        self.candidate_memory = CandidateMemory()
        self.conv_state = ConversationState()

    # ----------------------------------------------------------------------
    # Google Sheets connection (lazy)
    # ----------------------------------------------------------------------
    def _get_sheet_manager(self):
        if self._sheet_manager is None:
            spreadsheet_id = "1urfMsi0STMnFsc9IVpIvg2BkzbFgbJrsZ0CzbrC7axo"
            self._sheet_manager = SheetManager(spreadsheet_id)
        return self._sheet_manager

    # ----------------------------------------------------------------------
    # Helper for supervisor assignment
    # ----------------------------------------------------------------------
    def _assign_supervisor(self, field: str) -> str:
        return assign_supervisor(field)

    # ----------------------------------------------------------------------
    # Data entry processing with memory and pending state (expects a dict)
    # ----------------------------------------------------------------------
    def _process_data_entry(self, sender: str, fields: dict, ai_response: str, original_text: str = ""):
        name = fields.get('name')
        field = fields.get('field')

        # --- FINAL VALIDATION LAYER ---
        # Check existence and length
        if not name or not field or len(name.strip()) < 2 or len(field.strip()) < 2:
            logger.info(f"Invalid data skipped: name='{name}', field='{field}'")
            self.send_message("Please send candidate details (name and field).")
            return

        # Check for question words in name/field (safety)
        question_words = ['kitne', 'kya', 'kaun', 'kyun', 'kaise', 'kab', 'kitna', 'kitni',
                        'what', 'where', 'who', 'why', 'how', 'which', 'when', 'how many',
                        'آج', 'کل', 'آیا', 'کتنے', 'کیا', 'کیوں', 'کیسے', 'کب', 'کتنا', 'کتنی']
        if name.lower() in question_words or field.lower() in question_words:
            logger.warning(f"Rejected suspicious data: name='{name}', field='{field}'")
            self.send_message("Please send candidate details (name and field).")
            return

        # Check if original text contains a question mark (final safety)
        if original_text and '?' in original_text:
            logger.warning(f"Rejected because original message contains '?': {original_text[:100]}")
            self.send_message("I received a question, but no candidate data. Please send data as name and field.")
            return
        # --- END VALIDATION ---

        # Duplicate check
        if self.candidate_memory.candidate_exists(name):
            self.send_message(f"{name} pehle hi register ho chuka hai.")
            self.conv_state.clear_pending(sender)
            return

        # Prepare row data
        today = date.today().isoformat()
        row_data = {
            'Name': name,
            'Field': field,
            'Registration Date': today,
            'Supervisor': self._assign_supervisor(field)
        }
        if 'joining_date' in fields and fields['joining_date'] and fields['joining_date'] != "unknown":
            row_data['Joining Date'] = fields['joining_date']
        if 'salary' in fields and fields['salary']:
            row_data['Salary'] = fields['salary']
        if 'commission' in fields and fields['commission']:
            row_data['Commission'] = fields['commission']

        try:
            sheet_manager = self._get_sheet_manager()
            sheet_manager.ensure_columns(list(row_data.keys()))
            headers = sheet_manager.worksheet.row_values(1)
            row_values = [row_data.get(h, '') for h in headers]
            sheet_manager.worksheet.append_row(row_values)
            logger.info(f"Stored row with fields: {list(row_data.keys())}")

            # Update memories
            user = self.memory.get_user(sender)
            if user:
                self.memory.update_user(sender, name=name, field=field)
            else:
                self.memory.add_user(sender, name, field)
            self.candidate_memory.add_candidate(name, field)
            self.conv_state.clear_pending(sender)

            # Confirmation
            joining_date = fields.get('joining_date')
            if joining_date in [None, "", "unknown"]:
                self.send_message(f"Thank you! {name} registered as {field}. Please share joining date if available.")
            else:
                self.send_message(f"Thank you! {name} registered as {field} with joining date {joining_date}.")
        except Exception as e:
            logger.error(f"Google Sheets error: {e}", exc_info=True)
            self.send_message("Sorry, I couldn't save your data.")

    # ----------------------------------------------------------------------
    # Personal query answering from user memory
    # ----------------------------------------------------------------------
    def _answer_personal_query(self, text: str, sender: str) -> str:
        user = self.memory.get_user(sender)
        if not user:
            return None
        name = user.get("name", "")
        field = user.get("field", "")
        text_lower = text.lower().strip()

        if any(w in text_lower for w in ["apply", "register", "submit"]):
            if field:
                return f"Ji, aap {field} field mein apply kar chuke hain."
            else:
                return "Aap ne apply kiya hai, lekin field information nahi mili."
        elif "field" in text_lower:
            if field:
                return f"Aap ka field {field} hai."
            else:
                return "Aap ne abhi field share nahi kiya."
        elif "name" in text_lower:
            if name:
                return f"Aap ka name {name} hai."
            else:
                return "Aap ne abhi apna name share nahi kiya."
        return None

    # ----------------------------------------------------------------------
    # Chat selection and panel detection (unchanged)
    # ----------------------------------------------------------------------
    def _select_chat(self) -> bool:
        try:
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.ID, "pane-side")))
            wait.until(EC.presence_of_element_located((By.XPATH, "//div[@id='pane-side']//div[@role='row']")))

            try:
                chat_xpath = f"//div[@title='{self.chat_name}']"
                chat_element = wait.until(EC.element_to_be_clickable((By.XPATH, chat_xpath)))
                chat_element.click()
                logger.info(f"Selected chat: {self.chat_name} (by title)")
                return True
            except Exception:
                logger.debug("Exact title not found, trying text content.")

            rows = self.driver.find_elements(By.XPATH, "//div[@id='pane-side']//div[@role='row']")
            for row in rows:
                try:
                    name_elem = row.find_element(By.XPATH, ".//span[@dir='auto']")
                    chat_text = name_elem.text.strip()
                except Exception:
                    chat_text = row.text.strip().split('\n')[0]
                if chat_text.lower() == self.chat_name.lower():
                    row.click()
                    logger.info(f"Selected chat: {chat_text} (exact text)")
                    return True

            for row in rows:
                try:
                    name_elem = row.find_element(By.XPATH, ".//span[@dir='auto']")
                    chat_text = name_elem.text.strip()
                except Exception:
                    chat_text = row.text.strip().split('\n')[0]
                if self.chat_name.lower() in chat_text.lower():
                    row.click()
                    logger.info(f"Selected chat: {chat_text} (partial match)")
                    return True

            available = []
            for row in rows:
                try:
                    name_elem = row.find_element(By.XPATH, ".//span[@dir='auto']")
                    available.append(name_elem.text.strip())
                except Exception:
                    available.append(row.text.strip().split('\n')[0])
            logger.error(f"Chat '{self.chat_name}' not found. Available: {available}")
            return False
        except Exception as e:
            logger.error(f"Error selecting chat: {e}")
            return False

    def _wait_for_message_panel(self) -> bool:
        selectors = [
            (By.ID, "main"),
            (By.XPATH, "//div[@role='region']"),
            (By.XPATH, "//div[contains(@class, 'copyable-area')]")
        ]
        wait = WebDriverWait(self.driver, 10)
        for by, selector in selectors:
            try:
                wait.until(EC.presence_of_element_located((by, selector)))
                logger.info(f"Message panel detected using selector: {selector}")
                return True
            except TimeoutException:
                logger.debug(f"Selector {selector} not found, trying next.")
        logger.error("All message panel selectors failed.")
        return False

    def _wait_for_messages(self, timeout: int = 10) -> bool:
        row_selectors = [
            "//div[@data-testid='conversation-message-row']",
            "//div[contains(@class, 'message-in') or contains(@class, 'message-out')]",
            "//div[contains(@class, '_amjv')]",
            "//div[@data-testid='conversation-panel-messages']//div[contains(@class, 'message')]"
        ]
        for selector in row_selectors:
            try:
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                logger.info(f"Messages found using selector: {selector}")
                return True
            except TimeoutException:
                logger.debug(f"Messages not found with selector: {selector}")
                continue
        logger.warning("No message rows detected after waiting.")
        return False

    def _get_message_elements(self) -> list:
        selectors = [
            "//div[@data-testid='conversation-message-row']",
            "//div[contains(@class, 'message-in') or contains(@class, 'message-out')]",
            "//div[contains(@class, '_amjv')]",
            "//div[@data-testid='conversation-panel-messages']//div[contains(@class, 'message')]"
        ]
        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.XPATH, selector)
                if elements:
                    logger.debug(f"Found {len(elements)} messages using selector: {selector}")
                    return elements
            except:
                continue
        logger.debug("No message elements found with any selector.")
        return []

    def _process_new_messages(self) -> None:
        """Fetch message rows, identify new ones, and process them. Skip outgoing messages."""
        messages = self._get_message_elements()
        if not messages:
            logger.debug("No message rows found.")
            return
        for msg in messages:
            try:
                # Skip messages sent by the bot (outgoing)
                class_name = msg.get_attribute("class") or ""
                if "message-out" in class_name:
                    logger.debug("Skipping own message (outgoing).")
                    continue

                msg_id = self.parser.get_message_id(msg)
                if msg_id in self.processed_ids:
                    continue
                self.processed_ids.add(msg_id)
                logger.debug(f"Processing new message ID: {msg_id}")
                data_id = self.parser.get_data_id(msg)
                self._process_message_element(msg, data_id)
            except StaleElementReferenceException:
                logger.debug("Stale element, skipping.")
                continue
            except Exception as e:
                logger.error(f"Error processing message: {e}")

    def send_message(self, text: str, retries: int = 3) -> bool:
        if not text or not text.strip():
            logger.warning("Attempted to send empty message.")
            return False
        for attempt in range(retries):
            try:
                if attempt > 0:
                    time.sleep(2)
                selectors = [
                    "//div[@data-testid='conversation-compose-box-input']",
                    "//div[@contenteditable='true'][@data-tab='3']",
                    "//div[@contenteditable='true'][@role='textbox']",
                    "//div[@contenteditable='true']",
                ]
                input_box = None
                for selector in selectors:
                    try:
                        input_box = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                        if input_box:
                            logger.debug(f"Found input box with selector: {selector}")
                            break
                    except Exception:
                        continue
                if not input_box:
                    logger.error("Could not locate message input box after all selectors.")
                    continue
                self.driver.execute_script("arguments[0].scrollIntoView(true);", input_box)
                time.sleep(0.5)
                input_box.click()
                input_box.clear()
                input_box.send_keys(text)
                input_box.send_keys(Keys.ENTER)
                logger.info(f"Sent message: {text[:50]}...")
                return True
            except StaleElementReferenceException:
                logger.warning(f"Stale element on attempt {attempt+1}, retrying...")
            except Exception as e:
                logger.error(f"Failed to send message (attempt {attempt+1}): {e}")
        logger.error(f"Failed to send message after {retries} attempts.")
        return False

    # ----------------------------------------------------------------------
    # Main processing of a single message element
    # ----------------------------------------------------------------------
    def _process_message_element(self, element, data_id=None):
        if self.parser.is_voice_message(element):
            logger.info("Voice message detected")
            downloaded = self.downloader.download_voice_message(self.driver, element, data_id)
            if downloaded:
                downloaded_path = Path(downloaded)
                if downloaded_path.suffix.lower() == '.ogg':
                    try:
                        wav_path = AudioConverter.convert_ogg_to_wav(downloaded_path)
                        logger.info(f"Converted to WAV: {wav_path}")
                        downloaded = str(wav_path)
                    except Exception as e:
                        logger.error(f"Audio conversion failed: {e}")

                if downloaded and Path(downloaded).suffix.lower() == '.wav':
                    raw_text = transcribe_audio(downloaded)
                    if raw_text:
                        cleaned_text = TextCleaner.clean_text(raw_text)
                        logger.info(f"Cleaned text (first 200): {cleaned_text[:200]}")
                        if not cleaned_text or not TextValidator.is_valid(cleaned_text):
                            logger.warning("Invalid or garbage text, ignoring.")
                            return

                        sender = self.parser.get_sender_name(element)
                        msg_type = MessageClassifier.classify_message(cleaned_text)
                        logger.info(f"Voice classified as: {msg_type}")

                        # --- QUERY HANDLING (both personal and aggregate) ---
                        if msg_type == 'query':
                            # First try personal query (uses user memory)
                            personal_answer = self._answer_personal_query(cleaned_text, sender)
                            if personal_answer:
                                time.sleep(1)
                                self.send_message(personal_answer)
                                self.memory.update_last_interaction(sender)
                                return

                            # Then use the spreadsheet query handler
                            try:
                                sheet_manager = self._get_sheet_manager()
                                all_data = sheet_manager.get_all_data()
                                qh = QueryHandler(all_data)
                                answer = qh.answer(cleaned_text)
                                logger.info(f"Query answer: {answer}")
                                self.send_message(answer)
                                self.memory.update_last_interaction(sender)
                            except Exception as e:
                                logger.error(f"Query handler error: {e}", exc_info=True)
                                self.send_message("Sorry, I couldn't answer that.")
                            return

                        # --- DATA or MIXED (use AI parser) ---
                        if len(cleaned_text) > 1500:
                            cleaned_text = cleaned_text[:1500] + "..."

                        try:
                            ai_result = parse_with_ai(cleaned_text)
                            name = ai_result.get('name')
                            field = ai_result.get('field')
                            if name and field:
                                self._process_data_entry(sender, ai_result, "", cleaned_text)
                            else:
                                # Fallback simple extraction
                                words = cleaned_text.split()
                                name = words[0] if words else None
                                field = " ".join(words[1:]) if len(words) > 1 else ""
                                if name and field:
                                    self._process_data_entry(sender, {"name": name, "field": field, "joining_date": "unknown"}, "", cleaned_text)
                                else:
                                    self.send_message("Please send candidate details (name and field).")
                        except Exception as e:
                            logger.error(f"Data processing error: {e}", exc_info=True)
                            self.send_message("Sorry, I couldn't process your data.")
                    else:
                        logger.warning("Transcription empty.")
            else:
                logger.warning("Voice download failed.")
        else:
            # --- TEXT MESSAGE ---
            text = self.parser.get_message_text(element)
            if text:
                cleaned_text = TextCleaner.clean_text(text)
                if not cleaned_text or not TextValidator.is_valid(cleaned_text):
                    logger.warning("Invalid text, ignoring.")
                    return

                sender = self.parser.get_sender_name(element)
                msg_type = MessageClassifier.classify_message(cleaned_text)
                logger.info(f"Text classified as: {msg_type}")

                # --- QUERY HANDLING (same as voice) ---
                if msg_type == 'query':
                    personal_answer = self._answer_personal_query(cleaned_text, sender)
                    if personal_answer:
                        time.sleep(1)
                        self.send_message(personal_answer)
                        self.memory.update_last_interaction(sender)
                        return
                    try:
                        sheet_manager = self._get_sheet_manager()
                        all_data = sheet_manager.get_all_data()
                        qh = QueryHandler(all_data)
                        answer = qh.answer(cleaned_text)
                        logger.info(f"Text query answer: {answer}")
                        self.send_message(answer)
                        self.memory.update_last_interaction(sender)
                    except Exception as e:
                        logger.error(f"Query handler error: {e}", exc_info=True)
                        self.send_message("Sorry, I couldn't answer that.")
                    return

                # --- DATA or MIXED (AI parser) ---
                if len(cleaned_text) > 1500:
                    cleaned_text = cleaned_text[:1500] + "..."

                try:
                    ai_result = parse_with_ai(cleaned_text)
                    name = ai_result.get('name')
                    field = ai_result.get('field')
                    if name and field:
                        self._process_data_entry(sender, ai_result, "", cleaned_text)
                    else:
                        words = cleaned_text.split()
                        name = words[0] if words else None
                        field = " ".join(words[1:]) if len(words) > 1 else ""
                        if name and field:
                            self._process_data_entry(sender, {"name": name, "field": field, "joining_date": "unknown"}, "", cleaned_text)
                        else:
                            self.send_message("Please send candidate details (name and field).")
                except Exception as e:
                    logger.error(f"Data processing error: {e}", exc_info=True)
                    self.send_message("Sorry, I couldn't process your data.")
            else:
                if not self._debug_printed:
                    try:
                        outer = element.get_attribute("outerHTML")
                        logger.debug(f"Unknown message HTML: {outer[:500]}")
                        self._debug_printed = True
                    except:
                        pass
                logger.info("Non‑text, non‑voice message")
        # ----------------------------------------------------------------------
    # Main loop
    # ----------------------------------------------------------------------
    def listen(self) -> None:
        logger.info(f"Starting listener for chat: {self.chat_name}")
        if not self._select_chat():
            logger.error("Could not select chat. Exiting.")
            return
        if not self._wait_for_message_panel():
            logger.error("Message panel not found. Exiting.")
            return
        if not self._wait_for_messages():
            logger.info("No messages found in chat (empty chat).")
        time.sleep(2)

        while True:
            try:
                self._process_new_messages()
                time.sleep(self.poll_interval)
            except KeyboardInterrupt:
                logger.info("Listener stopped by user.")
                break
            except Exception as e:
                logger.error(f"Unexpected error in listener loop: {e}")
                time.sleep(self.poll_interval)