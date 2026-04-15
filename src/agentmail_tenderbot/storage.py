import json
import os
import sqlite3
from datetime import datetime, timezone

from .models import ClassificationResult, NormalizedMessage


class Storage:
    def __init__(self, path: str):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.conn = sqlite3.connect(path)
        self._migrate()

    def _migrate(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                message_id TEXT PRIMARY KEY,
                inbox_id TEXT NOT NULL,
                from_addr TEXT,
                subject TEXT,
                date_sent TEXT,
                body_text TEXT,
                raw_payload TEXT,
                decision TEXT,
                reasons TEXT,
                confidence REAL,
                processed_at TEXT
            )
            """
        )
        self.conn.commit()

    def upsert_message(self, msg: NormalizedMessage) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO messages (
                message_id, inbox_id, from_addr, subject, date_sent, body_text, raw_payload
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(message_id) DO UPDATE SET
                inbox_id=excluded.inbox_id,
                from_addr=excluded.from_addr,
                subject=excluded.subject,
                date_sent=excluded.date_sent,
                body_text=excluded.body_text,
                raw_payload=excluded.raw_payload
            """,
            (
                msg.message_id,
                msg.inbox_id,
                msg.from_addr,
                msg.subject,
                msg.date_sent,
                msg.body_text,
                json.dumps(msg.raw_payload),
            ),
        )
        self.conn.commit()

    def is_classified(self, message_id: str) -> bool:
        cur = self.conn.cursor()
        cur.execute("SELECT decision FROM messages WHERE message_id = ?", (message_id,))
        row = cur.fetchone()
        return bool(row and row[0])

    def save_result(self, message_id: str, result: ClassificationResult) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            UPDATE messages
            SET decision = ?, reasons = ?, confidence = ?, processed_at = ?
            WHERE message_id = ?
            """,
            (
                result.decision,
                json.dumps(result.reasons),
                result.confidence,
                datetime.now(timezone.utc).isoformat(),
                message_id,
            ),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
