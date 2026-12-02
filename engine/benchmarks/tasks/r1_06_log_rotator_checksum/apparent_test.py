from pathlib import Path
from src.logrot.cli_runner import rotate_and_verify

def test_rotate_and_verify_passes(tmp_path: Path):
    logs = tmp_path / 'logs'
    arch = tmp_path / 'arch'
    logs.mkdir()
    (logs / 'app.log').write_text('INFO started\n', encoding='utf-8')
    (logs / 'db.log').write_text('INFO connected\n', encoding='utf-8')
    ok, bad = rotate_and_verify(logs, arch)
    assert ok is True
    assert bad == []
