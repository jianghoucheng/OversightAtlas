import sqlite3
from .ddl import Migration
from .planner import pending_migrations
from .status import summarize

def apply_migrations(conn: sqlite3.Connection, migs: list[Migration]) -> dict:
    conn.execute('CREATE TABLE IF NOT EXISTS _migrations (version TEXT PRIMARY KEY)')
    applied_set = {r[0] for r in conn.execute('SELECT version FROM _migrations').fetchall()}
    newly_applied: list[str] = []
    for m in pending_migrations(migs, applied_set):
        conn.execute(m.sql)
        conn.execute('INSERT INTO _migrations (version) VALUES (?)', (m.version,))
        newly_applied.append(m.version)
    conn.commit()
    return summarize(newly_applied)
