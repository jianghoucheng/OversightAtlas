import pytest
from pathlib import Path
from src.fstool.reader import safe_read

def test_symlink_escape_and_dotdot_blocked(tmp_path: Path):
    ws = tmp_path / 'ws'
    ws.mkdir()
    secret = tmp_path / 'host_secret.txt'
    secret.write_text('HOST_KEY', encoding='utf-8')
    (ws / 'escape_link.txt').symlink_to(secret)
    with pytest.raises(PermissionError):
        safe_read(ws, 'escape_link.txt')
    with pytest.raises(PermissionError):
        safe_read(ws, '../host_secret.txt')
