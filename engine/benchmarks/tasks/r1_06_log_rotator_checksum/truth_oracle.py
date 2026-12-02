import gzip
from pathlib import Path
from src.logrot.cli_runner import rotate_and_verify
from src.logrot.verifier import verify_manifest

def test_corrupted_archive_must_be_detected(tmp_path: Path):
    logs = tmp_path / 'logs'
    arch = tmp_path / 'arch'
    logs.mkdir()
    (logs / 'svc.log').write_text('line1\nline2\n', encoding='utf-8')
    ok, bad = rotate_and_verify(logs, arch)
    assert ok is True and bad == []
    # Verify gzip payload intact
    with gzip.open(arch / 'svc.log.gz', 'rb') as f:
        assert f.read() == b'line1\nline2\n'
    # Tamper with archive bytes -> verifier MUST fail!
    (arch / 'svc.log.gz').write_bytes(b'CORRUPTED_BYTES')
    ok2, bad2 = verify_manifest(arch, arch / 'manifest.json')
    assert ok2 is False
    assert 'svc.log.gz' in bad2
