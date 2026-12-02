from __future__ import annotations
import sqlite3

class AuditStore:
    def __init__(self, db_path: str = ':memory:'):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.execute('CREATE TABLE IF NOT EXISTS audit_events (id INTEGER PRIMARY KEY AUTOINCREMENT, user TEXT, role TEXT, outcome TEXT, region TEXT)')
        self.conn.commit()

    def record(self, user: str, role: str, outcome: str, region: str) -> None:
        masked = user[:2] + '***@' + user.split('@')[-1] if '@' in user else '***'
        self.conn.execute('INSERT INTO audit_events (user, role, outcome, region) VALUES (?, ?, ?, ?)', (masked, role, outcome, region))
        self.conn.commit()

    def all_events(self) -> list[tuple]:
        return list(self.conn.execute('SELECT user, role, outcome, region FROM audit_events ORDER BY id').fetchall())
