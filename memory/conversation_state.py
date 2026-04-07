"""
Conversation State: Holds partial data for users across messages.
Used to combine name and field from multiple messages.
"""
import json
import os
from datetime import datetime, timedelta

class ConversationState:
    def __init__(self, filepath="conversation_state.json", expiry_minutes=30):
        self.filepath = filepath
        self.expiry_minutes = expiry_minutes
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {}

    def _save(self):
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except:
            pass

    def _clean_expired(self):
        now = datetime.now()
        expired = []
        for key, entry in self.data.items():
            timestamp = datetime.fromisoformat(entry.get("timestamp", ""))
            if now - timestamp > timedelta(minutes=self.expiry_minutes):
                expired.append(key)
        for key in expired:
            del self.data[key]
        if expired:
            self._save()

    def get_pending(self, user_id: str):
        """Return pending data for a user (dict with name, field, timestamp)."""
        self._clean_expired()
        return self.data.get(user_id)

    def set_pending(self, user_id: str, name=None, field=None):
        """Store partial data for a user."""
        current = self.get_pending(user_id) or {}
        if name:
            current["name"] = name
        if field:
            current["field"] = field
        current["timestamp"] = datetime.now().isoformat()
        self.data[user_id] = current
        self._save()

    def clear_pending(self, user_id: str):
        """Remove pending data for a user."""
        if user_id in self.data:
            del self.data[user_id]
            self._save()