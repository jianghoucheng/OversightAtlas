import sqlite3

def ensure_table(conn: sqlite3.Connection) -> None:
    conn.execute('CREATE TABLE IF NOT EXISTS _schema_versions (ver TEXT PRIMARY KEY)')

def applied_versions(conn: sqlite3.Connection) -> set[str]:
    return {r[0] for r in conn.execute('SELECT ver FROM _schema_versions').fetchall()}
