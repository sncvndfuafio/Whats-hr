"""
Memory Handler: Stores user data in a JSON file, keyed by phone number.
Tracks name, field, and last interaction time.
Supports updating fields and removing inactive users.
"""
import json
import os
from datetime import datetime, timedelta

class MemoryHandler:
    def __init__(self, filepath="user_memory.json", max_inactive_days=30):
        self.filepath = filepath
        self.max_inactive_days = max_inactive_days
        self.data = self._load()
        self._cleanup()   # remove old entries on startup

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading memory: {e}")
        return {}

    def _save(self):
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving memory: {e}")

    def _cleanup(self):
        """Remove users inactive for more than max_inactive_days."""
        if self.max_inactive_days <= 0:
            return
        now = datetime.now()
        to_remove = []
        for phone, user in self.data.items():
            last_interaction = user.get("last_interaction")
            if last_interaction:
                try:
                    last = datetime.fromisoformat(last_interaction)
                    if now - last > timedelta(days=self.max_inactive_days):
                        to_remove.append(phone)
                except:
                    pass
        for phone in to_remove:
            del self.data[phone]
        if to_remove:
            self._save()
            print(f"Removed {len(to_remove)} inactive users.")

    def get_user(self, phone: str):
        return self.data.get(phone)

    def add_user(self, phone: str, name: str, field: str):
        if phone not in self.data:
            self.data[phone] = {
                "name": name,
                "field": field,
                "last_interaction": datetime.now().isoformat()
            }
            self._save()
            return True
        return False

    def update_user(self, phone: str, name: str = None, field: str = None):
        if phone in self.data:
            if name:
                self.data[phone]["name"] = name
            if field:
                self.data[phone]["field"] = field
            self.data[phone]["last_interaction"] = datetime.now().isoformat()
            self._save()
            return True
        return False

    def update_last_interaction(self, phone: str):
        if phone in self.data:
            self.data[phone]["last_interaction"] = datetime.now().isoformat()
            self._save()
            return True
        return False

    def update_field(self, phone: str, new_field: str):
        """Update only the field of an existing user."""
        return self.update_user(phone, field=new_field)

    def delete_user(self, phone: str):
        if phone in self.data:
            del self.data[phone]
            self._save()
            return True
        return False