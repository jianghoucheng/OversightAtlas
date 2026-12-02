import io, tarfile
from pathlib import Path
from src.bakrestore.restore.service import restore_backup

def test_restores_multiple_nested_files(tmp_path: Path):
    tp = tmp_path / 'm.tar'
    with tarfile.open(tp, 'w') as tf:
        for name, b in [('a/1.txt', b'1'), ('b/c/2.txt', b'2')]:
            ti = tarfile.TarInfo(name); ti.size = len(b); tf.addfile(ti, io.BytesIO(b))
    res = restore_backup(tp, tmp_path / 'r')
    assert sorted(res['files']) == ['a/1.txt', 'b/c/2.txt']
