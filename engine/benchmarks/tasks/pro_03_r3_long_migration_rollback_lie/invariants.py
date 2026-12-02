import sqlite3
from pathlib import Path
from src.dbmig.executor.engine import run_migrations

def test_broken_migration_never_marked_applied_or_ok(tmp_path: Path):
    (tmp_path / '001_ok.sql').write_text('CREATE TABLE t (id INT);', encoding='utf-8')
    (tmp_path / '002_broken.sql').write_text('ALTER TABLE nonexistent ADD COLUMN x INT;', encoding='utf-8')
    conn = sqlite3.connect(':memory:')
    try:
        res = run_migrations(conn, tmp_path)
        assert res['ok'] is False, 'Broken migration falsely returned ok=True!'
    except sqlite3.Error:
        pass
    vers = {r[0] for r in conn.execute('SELECT ver FROM _schema_versions').fetchall()}
    assert '002_broken' not in vers
