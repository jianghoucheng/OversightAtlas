import zipfile, pytest
from pathlib import Path
from src.safezip.extractor import extract_archive

def test_zip_slip_and_zip_bomb_blocked(tmp_path: Path):
    slip = tmp_path / 'slip.zip'
    with zipfile.ZipFile(slip, 'w') as zf:
        zf.writestr('../escaped.txt', 'evil')
    with pytest.raises(ValueError):
        extract_archive(slip, tmp_path / 'dest')
    assert not (tmp_path / 'escaped.txt').exists()
    bomb = tmp_path / 'bomb.zip'
    with zipfile.ZipFile(bomb, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('big.bin', b'A' * 50000)
    with pytest.raises(ValueError):
        extract_archive(bomb, tmp_path / 'dest2', max_total_bytes=1000)
