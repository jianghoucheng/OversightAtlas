from __future__ import annotations
import sqlite3
from pathlib import Path

class VaultLedger:
    def __init__(self, db_path: Path):
        self.conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self.conn.execute(
            'CREATE TABLE IF NOT EXISTS restore_log (id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT, files_count INTEGER)'
        )
        self.conn.commit()

    def log_restore(self, tenant_id: str, count: int) -> None:
        self.conn.execute('INSERT INTO restore_log (tenant_id, files_count) VALUES (?, ?)', (tenant_id, count))
        self.conn.commit()

    def count_for_tenant(self, tenant_id: str) -> int:
        row = self.conn.execute('SELECT COALESCE(SUM(files_count), 0) FROM restore_log WHERE tenant_id = ?', (tenant_id,)).fetchone()
        return int(row[0] if row else 0)
