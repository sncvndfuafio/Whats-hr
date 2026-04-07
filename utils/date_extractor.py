import re

class DateExtractor:
    MONTHS = {
        'january': 'January', 'february': 'February', 'march': 'March', 'april': 'April',
        'may': 'May', 'june': 'June', 'july': 'July', 'august': 'August',
        'september': 'September', 'october': 'October', 'november': 'November', 'december': 'December',
        'jan': 'January', 'feb': 'February', 'mar': 'March', 'apr': 'April',
        'jun': 'June', 'jul': 'July', 'aug': 'August', 'sep': 'September', 'oct': 'October', 'nov': 'November', 'dec': 'December',
        # Urdu months (common)
        'مارچ': 'March', 'اپریل': 'April', 'مئی': 'May', 'جون': 'June', 'جولائی': 'July', 'اگست': 'August',
        'ستمبر': 'September', 'اکتوبر': 'October', 'نومبر': 'November', 'دسمبر': 'December'
    }

    @staticmethod
    def extract(text: str) -> str:
        """Return first found date in format 'DD Month' or empty string."""
        text_lower = text.lower()
        # Look for patterns like "10 March", "12 مارچ", "joining date 9 March"
        # First, normalise Urdu month names
        for urdu, eng in DateExtractor.MONTHS.items():
            if urdu in text:
                text = text.replace(urdu, eng)
        # Match "DD Month" (day number and month name)
        pattern = r'\b(\d{1,2})\s+(' + '|'.join(DateExtractor.MONTHS.values()) + r')\b'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            day = match.group(1)
            month = match.group(2)
            return f"{day} {month}"
        return ""