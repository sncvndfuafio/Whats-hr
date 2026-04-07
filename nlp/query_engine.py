"""
Query Engine: Answers natural language queries about student records.
Supports counting by supervisor, field, or total, and fetching individual student info.
"""
import re
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class QueryEngine:
    """
    Process user queries and return answers based on the provided dataset.
    """

    def __init__(self, data: List[Dict[str, str]]):
        """
        Initialize with student records.

        Args:
            data (list): List of dicts with keys "Name", "Field", "Supervisor", "Registration Date".
        """
        self.data = data
        logger.debug(f"QueryEngine initialized with {len(data)} records.")

    def process_query(self, query: str) -> str:
        """
        Main entry point: process the query and return a natural language answer.

        Args:
            query (str): The user's question (e.g., "Usman ke under kitne students hain?").

        Returns:
            str: The answer.
        """
        query_lower = query.lower().strip()
        logger.debug(f"Processing query: {query}")

        # 1. Check for individual student name (e.g., "Bilal" or "Bilal kahan hai?")
        student = self._extract_student_name(query_lower)
        if student:
            return self._student_info(student)

        # 2. Check for supervisor name
        supervisor = self._extract_supervisor(query_lower)
        if supervisor:
            return self._count_by_supervisor(supervisor)

        # 3. Check for field name
        field = self._extract_field(query_lower)
        if field:
            return self._count_by_field(field)

        # 4. Fallback: total count if "kitne" or "how many"
        if "kitne" in query_lower or "how many" in query_lower:
            return self._total_count()

        # If nothing matches, return generic
        return "Maafi, main samajh nahi saka. Please dubara puchen."

    # --- Helper methods ---

    def _extract_student_name(self, query: str) -> str:
        """Return the first student name found in the query, else None."""
        for record in self.data:
            name = record.get("Name", "")
            if name.lower() in query:
                return name
        return None

    def _extract_supervisor(self, query: str) -> str:
        """Return the first supervisor name found in the query, else None."""
        # Get all unique supervisors from data
        supervisors = set(rec.get("Supervisor", "") for rec in self.data)
        for sup in supervisors:
            if sup.lower() in query:
                return sup
        return None

    def _extract_field(self, query: str) -> str:
        """Return the first field name found in the query, else None."""
        fields = set(rec.get("Field", "") for rec in self.data)
        for field in fields:
            if field.lower() in query:
                return field
        return None

    def _count_by_supervisor(self, supervisor: str) -> str:
        """Return count of students under a supervisor."""
        count = sum(1 for rec in self.data if rec.get("Supervisor") == supervisor)
        if count == 0:
            return f"{supervisor} ke under koi student nahi hai."
        return f"{supervisor} ke under {count} student{' hain' if count > 1 else ' hai'}."

    def _count_by_field(self, field: str) -> str:
        """Return count of students in a field."""
        count = sum(1 for rec in self.data if rec.get("Field") == field)
        if count == 0:
            return f"{field} me koi student nahi hai."
        return f"{field} me {count} student{' hain' if count > 1 else ' hai'}."

    def _total_count(self) -> str:
        """Return total number of students."""
        count = len(self.data)
        if count == 0:
            return "Abhi koi student register nahi hua."
        return f"Total {count} student{' hain' if count > 1 else ' hai'}."

    def _student_info(self, name: str) -> str:
        """Return details for a specific student."""
        for rec in self.data:
            if rec.get("Name") == name:
                field = rec.get("Field", "unknown")
                supervisor = rec.get("Supervisor", "unknown")
                date = rec.get("Registration Date", "unknown")
                return f"{name} {field} me hai aur {supervisor} supervisor hai. Registration date: {date}."
        return f"{name} naam ka koi student nahi mila."


# Example usage
if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)

    sample_data = [
        {"Name": "Bilal", "Field": "Web Development", "Supervisor": "Usman", "Registration Date": "2026-03-28"},
        {"Name": "Hamza", "Field": "Graphic Design", "Supervisor": "Sara", "Registration Date": "2026-03-28"},
        {"Name": "Sara", "Field": "Data Science", "Supervisor": "Hamza", "Registration Date": "2026-03-28"},
    ]

    engine = QueryEngine(sample_data)

    queries = [
        "Usman ke under kitne students hain?",
        "Web Development me kitne students hain?",
        "Bilal kahan hai?",
        "Total students kitne hain?",
        "Sara ke under kitne hain?",
        "Graphic Design me students",
        "Unknown field",
    ]

    for q in queries:
        print(f"Q: {q}")
        print(f"A: {engine.process_query(q)}\n")