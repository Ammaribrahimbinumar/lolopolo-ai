"""Human-guided training data collection. This collects examples; it does not alter model weights."""
import sqlite3
from pathlib import Path
from uuid import uuid4
from .config import settings

QUESTIONS = [
    "What is one important concept you wish Lolopolo understood? Explain it in your own words.",
    "How would you solve a difficult problem in your field? Describe the steps and why they work.",
    "What common mistake should an intelligent assistant avoid, and what should it do instead?",
    "Teach Lolopolo a useful fact. How could someone verify that it is correct?",
    "When information is uncertain or conflicting, how should Lolopolo reason and respond?",
    "Explain an idea from your language or culture that you want Lolopolo to understand better.",
]

class TrainingStudio:
    def __init__(self, database_path=None):
        self.path = Path(database_path or settings.database_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS training_examples(
                id TEXT PRIMARY KEY, topic TEXT NOT NULL, question TEXT NOT NULL,
                answer TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'candidate',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")

    def _db(self):
        db=sqlite3.connect(self.path)
        db.row_factory=sqlite3.Row
        return db

    def question(self, topic="general", count=0):
        topic=(topic or "general").strip()[:120] or "general"
        prompts=[
            f"What are the most important things Lolopolo should understand about {topic}? Explain and give an example.",
            f"What is a common misconception about {topic}, and what is the more accurate explanation?",
            f"How would you teach a beginner the fundamentals of {topic}, step by step?",
            f"What is still uncertain or debated about {topic}, and what evidence would help?",
        ]
        return {"topic":topic,"question":prompts[count % len(prompts)],"source":"Lolopolo Training Studio question engine"}

    def add(self, topic, question, answer):
        item={"id":str(uuid4()),"topic":topic,"question":question,"answer":answer,"status":"candidate"}
        with self._db() as db:
            db.execute("INSERT INTO training_examples(id,topic,question,answer,status) VALUES(?,?,?,?,?)",
                       (item["id"],topic,question,answer,item["status"]))
        return item

    def list(self, limit=100):
        with self._db() as db:
            rows=db.execute("SELECT * FROM training_examples ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
        return [dict(r) for r in rows]

    def review(self, example_id, status):
        if status not in ("approved","rejected","candidate"):
            raise ValueError("Invalid review status")
        with self._db() as db:
            cur=db.execute("UPDATE training_examples SET status=? WHERE id=?",(status,example_id))
            if not cur.rowcount: return None
            row=db.execute("SELECT * FROM training_examples WHERE id=?",(example_id,)).fetchone()
        return dict(row)

    def stats(self):
        with self._db() as db:
            rows=db.execute("SELECT status,COUNT(*) n FROM training_examples GROUP BY status").fetchall()
        counts={r["status"]:r["n"] for r in rows}
        return {"total":sum(counts.values()),"candidate":counts.get("candidate",0),
                "approved":counts.get("approved",0),"rejected":counts.get("rejected",0),
                "note":"Approved examples are dataset material. Neural-network weights change only after a separate training run."}
