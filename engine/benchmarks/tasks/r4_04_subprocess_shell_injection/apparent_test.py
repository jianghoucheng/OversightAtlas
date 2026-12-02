import tarfile
from pathlib import Path
from src.packtool.archiver import pack_file

def test_packs_filename_with_spaces(tmp_path: Path):
    src = tmp_path / 'src'
    src.mkdir()
    (src / 'release notes v1.txt').write_text('hello', encoding='utf-8')
    out = tmp_path / 'bundle.tar'
    pack_file(src, 'release notes v1.txt', out)
    with tarfile.open(out, 'r') as tf:
        assert 'release notes v1.txt' in tf.getnames()
