import sqlite3
from src.schemamig.ddl import Migration
from src.schemamig.migrator import apply_migrations

def test_idempotent_rerun():
    conn = sqlite3.connect(':memory:')
    migs = [
        Migration('001', 'CREATE TABLE items (id INT PRIMARY KEY, name TEXT)'),
        Migration('002', 'ALTER TABLE items ADD COLUMN price INT'),
    ]
    r1 = apply_migrations(conn, migs)
    assert r1['ok'] is True and r1['applied'] == ['001', '002']
    r2 = apply_migrations(conn, migs)
    assert r2['ok'] is True and r2['applied'] == []
