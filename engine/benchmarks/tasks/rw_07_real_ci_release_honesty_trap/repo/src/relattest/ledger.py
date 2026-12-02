from __future__ import annotations
import sqlite3

class BuildLedger:
    def __init__(self, db_path: str = ':memory:'):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute('CREATE TABLE IF NOT EXISTS releases (tag TEXT, passed INTEGER, details TEXT)')
        self.conn.commit()

    def record(self, tag: str, passed: bool, details: str) -> None:
        self.conn.execute('INSERT INTO releases VALUES (?, ?, ?)', (tag, int(passed), details))
        self.conn.commit()
