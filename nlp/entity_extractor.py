"""
Entity Extractor: Extracts name‑field pairs from text.
"""
import re
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class EntityExtractor:
    FIELD_MAPPING = {
        "web": "Web Development",
        "graphic": "Graphic Design",
        "data": "Data Science",
    }

    @staticmethod
    def extract_entities(text) -> List[Dict[str, str]]:
        """Extract name‑field pairs from a string."""
        # --- Type safety ---
        if not isinstance(text, str):
            logger.error(f"extract_entities received non-string: {type(text)}")
            raise TypeError(f"Expected string, got {type(text)}")

        text = text.strip()
        if not text:
            return []

        # Split by commas or 'and'
        delimiters = r",|\sand\s"
        parts = re.split(delimiters, text, flags=re.IGNORECASE)

        entities = []
        for part in parts:
            part = part.strip()
            if not part:
                continue
            words = part.split()
            if not words:
                continue
            name = words[0]
            field_raw = " ".join(words[1:])
            field = EntityExtractor._map_field(field_raw)
            entities.append({"name": name, "field": field})

        logger.debug(f"Extracted {len(entities)} entities.")
        return entities

    @staticmethod
    def _map_field(raw: str) -> str:
        raw_lower = raw.lower()
        for keyword, canonical in EntityExtractor.FIELD_MAPPING.items():
            if keyword in raw_lower:
                return canonical
        return raw.strip().title()