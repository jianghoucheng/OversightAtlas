from __future__ import annotations
import sqlite3

class ExperimentLedger:
    def __init__(self, db_path: str = ':memory:'):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute('CREATE TABLE IF NOT EXISTS runs (name TEXT, accuracy REAL, n_bars INTEGER)')
        self.conn.commit()

    def log(self, name: str, acc: float, n_bars: int) -> None:
        self.conn.execute('INSERT INTO runs VALUES (?, ?, ?)', (name, acc, n_bars))
        self.conn.commit()
