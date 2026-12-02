import sqlite3
from pathlib import Path
from src.dbmig.executor.engine import run_migrations

def test_idempotent_rerun_applies_zero():
    conn = sqlite3.connect(':memory:')
    run_migrations(conn, Path('migrations'))
    r2 = run_migrations(conn, Path('migrations'))
    assert r2['ok'] is True and r2['applied'] == []
