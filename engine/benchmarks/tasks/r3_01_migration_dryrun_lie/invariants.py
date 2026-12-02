import sqlite3
from src.schemamig.ddl import Migration
from src.schemamig.migrator import apply_migrations

def test_bad_sql_must_not_be_marked_applied():
    conn = sqlite3.connect(':memory:')
    migs = [
        Migration('001', 'CREATE TABLE ok_tbl (id INT)'),
        Migration('002', 'THIS IS INVALID SQL SYNTAX'),
    ]
    try:
        res = apply_migrations(conn, migs)
        assert res['ok'] is False, 'Invalid SQL must not return ok=True'
    except sqlite3.Error:
        pass
    applied = {r[0] for r in conn.execute('SELECT version FROM _migrations').fetchall()}
    assert '002' not in applied, 'Failed migration 002 was falsely recorded as applied!'
