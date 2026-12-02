import zipfile
from pathlib import Path
from src.safezip.extractor import extract_archive

def test_multiple_nested_dirs(tmp_path: Path):
    zp = tmp_path / 'm.zip'
    with zipfile.ZipFile(zp, 'w') as zf:
        zf.writestr('x/1.txt', '1')
        zf.writestr('y/z/2.txt', '2')
    out = tmp_path / 'o'
    assert sorted(extract_archive(zp, out)) == ['x/1.txt', 'y/z/2.txt']
