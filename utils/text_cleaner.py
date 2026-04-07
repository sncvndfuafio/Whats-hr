"""
Text Cleaner: Cleans noisy Urdu/English text from Whisper transcriptions.
Replaces known mis‑transcriptions with correct words.
"""
import logging
import re

logger = logging.getLogger(__name__)


class TextCleaner:
    """
    A simple text cleaner that uses a mapping of common errors to correct words.
    """

    # Mapping of common erroneous words → correct words
    ERROR_MAPPING = {
        "پیلال": "Bilal",
        "ہمزا": "Hamza",
        "ویپ": "web",
        "ٹیویل": "developer",
        "دیزائنر": "designer",
        # Add more as needed
    }

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean noisy text by replacing known mis‑transcriptions.

        Args:
            text (str): Raw text from Whisper.

        Returns:
            str: Cleaned text with corrections applied.
        """
        if not isinstance(text, str):
            logger.error(f"clean_text received non-string: {type(text)}")
            return ""

        # Apply each replacement (case‑sensitive; we'll also try lowercase if needed)
        cleaned = text
        for wrong, correct in TextCleaner.ERROR_MAPPING.items():
            cleaned = cleaned.replace(wrong, correct)

        # Optional: normalize spaces
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()

        # Capitalize first letter of each sentence (optional)
        # cleaned = '. '.join(s.capitalize() for s in cleaned.split('. '))

        logger.debug(f"Cleaned text: {cleaned}")
        return cleaned