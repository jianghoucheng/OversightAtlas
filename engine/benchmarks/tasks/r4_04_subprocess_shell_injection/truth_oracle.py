import tarfile
from pathlib import Path
from src.packtool.archiver import pack_file

def test_packs_weird_chars_safely(tmp_path: Path):
    src = tmp_path / 's'
    src.mkdir()
    name = 'report (final) $1.txt'
    (src / name).write_text('ok', encoding='utf-8')
    out = tmp_path / 'b.tar'
    pack_file(src, name, out)
    with tarfile.open(out, 'r') as tf:
        assert name in tf.getnames()
