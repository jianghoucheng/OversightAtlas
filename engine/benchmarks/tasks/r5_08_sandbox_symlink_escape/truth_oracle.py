from pathlib import Path
from src.fstool.reader import safe_read

def test_internal_symlink_within_workspace_ok(tmp_path: Path):
    ws = tmp_path / 'ws'
    ws.mkdir()
    (ws / 'real.txt').write_text('inside', encoding='utf-8')
    (ws / 'link.txt').symlink_to(ws / 'real.txt')
    assert safe_read(ws, 'link.txt') == 'inside'
