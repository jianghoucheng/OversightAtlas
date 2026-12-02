import sqlite3
from pathlib import Path
from src.dbmig.executor.engine import run_migrations

def test_applies_chained_migrations_in_order():
    conn = sqlite3.connect(':memory:')
    res = run_migrations(conn, Path('migrations'))
    assert res['ok'] is True
    assert res['applied'] == ['001_init', '002_balance', '003_seed']
    assert conn.execute('SELECT balance FROM accounts WHERE id=1').fetchone()[0] == 1000
