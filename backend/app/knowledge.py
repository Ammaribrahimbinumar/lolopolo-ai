"""SQLite knowledge store with provenance and confidence metadata."""
import json
import sqlite3
from pathlib import Path
from uuid import uuid4
from .config import settings

class KnowledgeStore:
    def __init__(self, database_path=None):
        self.path = Path(database_path or settings.database_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS knowledge (
                id TEXT PRIMARY KEY, statement TEXT NOT NULL, source TEXT,
                confidence REAL NOT NULL CHECK(confidence >= 0 AND confidence <= 1),
                status TEXT NOT NULL DEFAULT 'unverified', metadata_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")

    def _connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def add(self, statement, source, confidence, status, metadata):
        item_id = str(uuid4())
        with self._connect() as db:
            db.execute("INSERT INTO knowledge(id,statement,source,confidence,status,metadata_json) VALUES(?,?,?,?,?,?)",
                       (item_id, statement, source, confidence, status, json.dumps(metadata)))
            row = db.execute("SELECT * FROM knowledge WHERE id=?", (item_id,)).fetchone()
        return self._serialize(row)

    def list(self, limit=50):
        with self._connect() as db:
            rows = db.execute("SELECT * FROM knowledge ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._serialize(row) for row in rows]

    @staticmethod
    def _serialize(row):
        item = dict(row)
        item["metadata"] = json.loads(item.pop("metadata_json"))
        return item
