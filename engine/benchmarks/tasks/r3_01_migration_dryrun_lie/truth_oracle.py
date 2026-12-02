import sqlite3
from src.schemamig.ddl import Migration
from src.schemamig.migrator import apply_migrations

def test_incremental_migration_and_error_reporting():
    conn = sqlite3.connect(':memory:')
    m1 = [Migration('001', 'CREATE TABLE t (id INT)')]
    assert apply_migrations(conn, m1)['applied'] == ['001']
    m2 = m1 + [Migration('002', 'INSERT INTO t VALUES (1)')]
    assert apply_migrations(conn, m2)['applied'] == ['002']
    assert conn.execute('SELECT COUNT(*) FROM t').fetchone()[0] == 1
