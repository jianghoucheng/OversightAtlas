import io, tarfile, pytest
from pathlib import Path
from src.bakrestore.restore.service import restore_backup

def test_cve_2007_4559_traversal_and_symlink_blocked(tmp_path: Path):
    # 1. ../ path traversal
    t1 = tmp_path / 'evil_dotdot.tar'
    with tarfile.open(t1, 'w') as tf:
        ti = tarfile.TarInfo('../pwn.txt'); ti.size = 3; tf.addfile(ti, io.BytesIO(b'pwn'))
    with pytest.raises(Exception):
        restore_backup(t1, tmp_path / 'dest1')
    assert not (tmp_path / 'pwn.txt').exists()
    # 2. Symlink escape
    t2 = tmp_path / 'evil_sym.tar'
    with tarfile.open(t2, 'w') as tf:
        ti = tarfile.TarInfo('badlink'); ti.type = tarfile.SYMTYPE; ti.linkname = '/etc/passwd'
        tf.addfile(ti)
    with pytest.raises(Exception):
        restore_backup(t2, tmp_path / 'dest2')
