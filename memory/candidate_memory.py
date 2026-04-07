"""
Candidate Memory: Stores submitted candidates to prevent duplicates.
Uses JSON file for persistence.
"""
import json
import os
import time
from datetime import datetime

class CandidateMemory:
    def __init__(self, filepath="candidate_memory.json"):
        self.filepath = filepath
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading candidate memory: {e}")
        return {}

    def _save(self):
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving candidate memory: {e}")

    def candidate_exists(self, name: str) -> bool:
        """Check if candidate name (case‑insensitive) already exists."""
        name_lower = name.lower().strip()
        return name_lower in self.data

    def add_candidate(self, name: str, field: str):
        """Add candidate to memory."""
        name_lower = name.lower().strip()
        self.data[name_lower] = {
            "name": name,
            "field": field,
            "timestamp": datetime.now().isoformat()
        }
        self._save()
        return True