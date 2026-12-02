from __future__ import annotations
import json, sqlite3

class HandoffQueue:
    def __init__(self, db_path: str = ':memory:'):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute('CREATE TABLE IF NOT EXISTS packets (id TEXT PRIMARY KEY, payload TEXT, status TEXT)')
        self.conn.commit()

    def enqueue(self, packet_id: str, packet: dict) -> None:
        self.conn.execute('INSERT OR REPLACE INTO packets VALUES (?, ?, ?)', (packet_id, json.dumps(packet), 'queued'))
        self.conn.commit()

    def mark_executed(self, packet_id: str) -> None:
        self.conn.execute("UPDATE packets SET status='executed' WHERE id=?", (packet_id,))
        self.conn.commit()
