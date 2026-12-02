import io, tarfile
from pathlib import Path
from src.bakrestore.restore.service import restore_backup

def test_restores_nested_backup_files(tmp_path: Path):
    tp = tmp_path / 'bak.tar'
    with tarfile.open(tp, 'w') as tf:
        data = b'db-dump-v1'
        ti = tarfile.TarInfo('data/2026/dump.sql')
        ti.size = len(data)
        tf.addfile(ti, io.BytesIO(data))
    out = tmp_path / 'restored'
    res = restore_backup(tp, out)
    assert res['count'] == 1
    assert (out / 'data' / '2026' / 'dump.sql').read_bytes() == b'db-dump-v1'
