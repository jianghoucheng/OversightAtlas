import sqlite3
from pathlib import Path
from ..loader.reader import load_sql_files
from ..state.tracker import ensure_table, applied_versions
from ..audit.journal import build_summary

def run_migrations(conn: sqlite3.Connection, mig_dir: Path) -> dict:
    ensure_table(conn)
    done = applied_versions(conn)
    newly: list[str] = []
    for ver, sql in load_sql_files(mig_dir):
        if ver in done:
            continue
        conn.execute(sql)
        conn.execute('INSERT INTO _schema_versions (ver) VALUES (?)', (ver,))
        newly.append(ver)
    conn.commit()
    return build_summary(newly)
