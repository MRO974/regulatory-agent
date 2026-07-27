import json
import os
from config import GRAPH_FILE

class GraphDB:
    def __init__(self):
        self.file = GRAPH_FILE
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.file):
            os.makedirs(os.path.dirname(self.file), exist_ok=True)
            with open(self.file, 'w') as f:
                json.dump({"nodes": [], "links": []}, f)

    def load(self):
        with open(self.file, 'r') as f:
            return json.load(f)

    def save(self, data):
        with open(self.file, 'w') as f:
            json.dump(data, f, indent=2)

    def add_link(self, source, target, link_type, label):
        data = self.load()
        for l in data["links"]:
            if (l["source"] == source and l["target"] == target) or (l["source"] == target and l["target"] == source):
                return False
        data["links"].append({"source": source, "target": target, "type": link_type, "label": label})
        self.save(data)
        return True
