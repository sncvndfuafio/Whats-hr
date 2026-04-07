import re

class TextValidator:
    @staticmethod
    def is_valid(text: str) -> bool:
        """Check if text is meaningful and not garbage."""
        if not text or len(text.strip()) < 3:
            return False

        # Check for excessive repetition (e.g., "word word word")
        words = text.split()
        if len(words) > 10:
            unique = set(words)
            if len(unique) / len(words) < 0.3:
                return False

        # Check for patterns like "ڈیٹ ڈیٹ ڈیٹ" (repeating same word)
        if re.search(r'\b(\w+)\s+\1\s+\1\b', text):
            return False

        # If text consists mostly of non-alphabetic or single letters
        alpha_count = sum(c.isalpha() for c in text)
        if alpha_count < 3:
            return False

        return True