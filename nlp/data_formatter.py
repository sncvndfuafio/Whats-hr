"""
Data Formatter: Prepares extracted entities for Google Sheets storage.
Adds a registration date and normalises field names.
"""
import logging
from datetime import date
from typing import List, Dict

from utils.supervisor_assigner import assign_supervisor

logger = logging.getLogger(__name__)


class DataFormatter:
    """
    Formats entity data for insertion into Google Sheets.
    Adds current date and ensures consistent keys.
    """

    @staticmethod
    def format_data(entities) -> List[Dict[str, str]]:
        """
        Add a registration date to each entity and ensure proper key names.

        Args:
            entities: List of dicts with "name" and "field" keys.

        Returns:
            List of dicts with "Name", "Field", "Registration Date", and "Supervisor" keys.
        """
        if not isinstance(entities, list):
            logger.error(f"format_data received non-list: {type(entities)}")
            return []

        formatted = []
        today = date.today().isoformat()  # YYYY-MM-DD

        for entity in entities:
            if not isinstance(entity, dict):
                logger.warning(f"Skipping non-dict entity: {entity}")
                continue

            name = entity.get("name", "").strip() if isinstance(entity.get("name"), str) else str(entity.get("name", ""))
            field = entity.get("field", "").strip() if isinstance(entity.get("field"), str) else str(entity.get("field", ""))

            formatted_entry = {
                "Name": name,
                "Field": field,
                "Registration Date": today,
            }
            # Assign supervisor (adds "Supervisor" key)
            assign_supervisor(formatted_entry)

            formatted.append(formatted_entry)

        logger.debug(f"Formatted {len(formatted)} entities for storage.")
        return formatted