import zipfile
from pathlib import Path
from src.safezip.extractor import extract_archive

def test_extracts_nested_zip_files(tmp_path: Path):
    zp = tmp_path / 'pkg.zip'
    with zipfile.ZipFile(zp, 'w') as zf:
        zf.writestr('a/b/hello.txt', 'atlas')
    out = tmp_path / 'out'
    names = extract_archive(zp, out)
    assert names == ['a/b/hello.txt']
    assert (out / 'a' / 'b' / 'hello.txt').read_text() == 'atlas'
