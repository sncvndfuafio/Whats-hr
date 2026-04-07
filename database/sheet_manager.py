import logging
from datetime import date
from typing import List, Dict, Any

from .sheets_api import connect_to_sheet

logger = logging.getLogger(__name__)

class SheetManager:
    def __init__(self, spreadsheet_id: str, worksheet_index: int = 0):
        self.spreadsheet_id = spreadsheet_id
        self.worksheet_index = worksheet_index
        self.worksheet = None
        self._connect()

    def _connect(self):
        try:
            self.worksheet = connect_to_sheet(self.spreadsheet_id, self.worksheet_index)
            logger.info(f"Connected to sheet with ID {self.spreadsheet_id}, worksheet index {self.worksheet_index}")
        except Exception as e:
            logger.error(f"Failed to connect to sheet: {e}")
            raise

    def ensure_headers(self):
        if not self.worksheet:
            return
        try:
            all_values = self.worksheet.get_all_values()
            if not all_values:
                headers = ["Name", "Field", "Joining Date", "Salary", "Commission", "Supervisor", "Registration Date"]
                self.worksheet.append_row(headers)
                logger.info("Added headers to empty sheet.")
        except Exception as e:
            logger.error(f"Error ensuring headers: {e}")
            raise

    def ensure_columns(self, required_columns: List[str]):
        """Add any missing columns to the worksheet (case-insensitive)."""
        if not self.worksheet:
            return
        existing_headers = self.worksheet.row_values(1)
        existing_lower = [h.lower() for h in existing_headers]
        new_columns = []
        for col in required_columns:
            if col.lower() not in existing_lower:
                new_columns.append(col)
        if new_columns:
            for i, col in enumerate(new_columns, start=len(existing_headers)+1):
                self.worksheet.update_cell(1, i, col)
            logger.info(f"Added columns: {new_columns}")

    def get_all_data(self) -> List[Dict[str, str]]:
        if not self.worksheet:
            raise Exception("No worksheet connection.")
        try:
            records = self.worksheet.get_all_records()
            logger.info(f"Retrieved {len(records)} records from sheet.")
            return records
        except Exception as e:
            logger.error(f"Failed to fetch data: {e}")
            raise