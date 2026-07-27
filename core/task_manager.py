import json
import os
import uuid
from datetime import datetime
from config import PENDING_FILE

class TaskManager:
    def __init__(self):
        self.file = PENDING_FILE
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.file):
            os.makedirs(os.path.dirname(self.file), exist_ok=True)
            with open(self.file, 'w') as f:
                json.dump([], f)

    def _load(self):
        with open(self.file, 'r') as f:
            return json.load(f)

    def _save(self, tasks):
        with open(self.file, 'w') as f:
            json.dump(tasks, f, indent=2)

    def get_pending(self):
        return [t for t in self._load() if t["status"] == "pending"]

    def approve(self, task_id, reviewer="test_user", comment=""):
        tasks = self._load()
        for t in tasks:
            if t["id"] == task_id:
                t["status"] = "approved"
                t["reviewed_at"] = datetime.now().isoformat()
                t["reviewed_by"] = reviewer
                t["comment"] = comment
                self._save(tasks)
                return t
        return None

    def reject(self, task_id, reviewer="test_user", comment=""):
        tasks = self._load()
        for t in tasks:
            if t["id"] == task_id:
                t["status"] = "rejected"
                t["reviewed_at"] = datetime.now().isoformat()
                t["reviewed_by"] = reviewer
                t["comment"] = comment
                self._save(tasks)
                return t
        return None
