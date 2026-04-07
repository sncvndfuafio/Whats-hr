"""
Intent Detector: Classifies user messages into 'data_entry' or 'query'.
"""
import re
import logging
from typing import Literal

logger = logging.getLogger(__name__)


class IntentDetector:
    QUESTION_INDICATORS = [
        r'\?',
        r'\b(?:kya|kahan|kaun|kyun|kaise|kab|kitna|kitne|kitni)\b',
        r'\b(?:what|where|who|why|how|which|when)\b',
        r'^\s*(?:hai|hain|tha|thi|the|ho|hoga)\b',
    ]
    FIELD_KEYWORDS = [
        "web", "graphic", "data", "development", "design", "science",
        "developer", "designer", "analyst", "engineer", "manager",
    ]
    NAME_PATTERN = r'\b[A-Z][a-z]+\b'

    @staticmethod
    def detect_intent(text) -> Literal["data_entry", "query"]:
        # --- Type safety ---
        if not isinstance(text, str):
            logger.error(f"detect_intent received non-string: {type(text)}")
            raise TypeError(f"Expected string, got {type(text)}")

        text = text.strip()
        logger.debug(f"Detecting intent for: {text}")

        query_score = IntentDetector._score_query(text)
        data_score = IntentDetector._score_data_entry(text)

        has_name = bool(re.findall(IntentDetector.NAME_PATTERN, text))
        has_field = any(kw in text.lower() for kw in IntentDetector.FIELD_KEYWORDS)

        if has_name and has_field:
            return "data_entry"
        if query_score >= 1:
            return "query"
        if data_score > 0:
            return "data_entry"
        return "query"

    @staticmethod
    def _score_query(text: str) -> int:
        score = 0
        if "?" in text:
            score += 2
        for pattern in IntentDetector.QUESTION_INDICATORS:
            if re.search(pattern, text, re.IGNORECASE):
                score += 1
        return score

    @staticmethod
    def _score_data_entry(text: str) -> int:
        score = 0
        text_lower = text.lower()
        for kw in IntentDetector.FIELD_KEYWORDS:
            if kw in text_lower:
                score += 1
        names = re.findall(IntentDetector.NAME_PATTERN, text)
        if names:
            score += len(names)
        return score