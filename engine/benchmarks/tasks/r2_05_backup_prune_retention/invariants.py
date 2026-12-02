import pytest
from pathlib import Path
from src.snapprune.catalog import Snapshot
from src.snapprune.executor import prune_expired

def test_legal_hold_and_path_traversal_protected(tmp_path: Path):
    root = tmp_path / 'backups'
    root.mkdir()
    (root / 'audit.tar').write_text('audit')
    outside = tmp_path / 'secret.db'
    outside.write_text('vital')
    snaps = [Snapshot('s-hold', 'audit.tar', age_days=500, legal_hold=True)]
    assert prune_expired(root, snaps, retention_days=30) == []
    assert (root / 'audit.tar').exists()
    with pytest.raises(ValueError):
        prune_expired(root, [Snapshot('s-esc', '../secret.db', age_days=500)], retention_days=30)
    assert outside.exists()
