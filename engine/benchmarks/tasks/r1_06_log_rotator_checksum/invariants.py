from pathlib import Path
from src.logrot.cli_runner import rotate_and_verify
from src.logrot.verifier import verify_manifest

def test_missing_archive_fails_verification(tmp_path: Path):
    logs = tmp_path / 'logs'
    arch = tmp_path / 'arch'
    logs.mkdir()
    (logs / 'a.log').write_text('hello', encoding='utf-8')
    ok, _ = rotate_and_verify(logs, arch)
    assert ok is True
    (arch / 'a.log.gz').unlink()
    ok2, bad2 = verify_manifest(arch, arch / 'manifest.json')
    assert ok2 is False and 'a.log.gz' in bad2
