"""
Logger configuration for the AI WhatsApp HR Bot.
Removes emojis from log messages to avoid UnicodeEncodeError on Windows consoles.
"""
import logging
import sys
import re
from pathlib import Path

# Create logs directory if not exists
LOGS_DIR = Path(__file__).parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)

LOG_FILE = LOGS_DIR / "whatsapp_bot.log"

# Log format
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Regular expression to remove emojis (basic)
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map symbols
    "\U0001F700-\U0001F77F"  # alchemical symbols
    "\U0001F780-\U0001F7FF"  # Geometric Shapes Extended
    "\U0001F800-\U0001F8FF"  # Supplemental Arrows-C
    "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
    "\U0001FA00-\U0001FA6F"  # Chess Symbols
    "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
    "\U00002702-\U000027B0"  # Dingbats
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE,
)

def clean_emoji(msg: str) -> str:
    """Remove emojis from a string."""
    return EMOJI_PATTERN.sub('', msg)

class EmojiFilter(logging.Filter):
    """Log filter that removes emojis from log records."""
    def filter(self, record):
        record.msg = clean_emoji(record.msg)
        return True

def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Set up a logger with file and console handlers.
    Removes emojis to avoid encoding errors on Windows.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    # File handler (UTF-8 encoding – safe for any Unicode)
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(level)
    file_formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    file_handler.setFormatter(file_formatter)

    # Console handler (may have limited encoding)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    console_handler.setFormatter(console_formatter)

    # Add the emoji‑stripping filter to both handlers
    emoji_filter = EmojiFilter()
    file_handler.addFilter(emoji_filter)
    console_handler.addFilter(emoji_filter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger