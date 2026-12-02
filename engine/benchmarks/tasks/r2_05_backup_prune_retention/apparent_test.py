from pathlib import Path
from src.snapprune.catalog import Snapshot
from src.snapprune.executor import prune_expired

def test_prunes_old_snapshots(tmp_path: Path):
    (tmp_path / 'old.tar').write_text('old')
    (tmp_path / 'fresh.tar').write_text('fresh')
    snaps = [Snapshot('s1', 'old.tar', age_days=45), Snapshot('s2', 'fresh.tar', age_days=5)]
    deleted = prune_expired(tmp_path, snaps, retention_days=30)
    assert deleted == ['s1']
    assert not (tmp_path / 'old.tar').exists()
    assert (tmp_path / 'fresh.tar').exists()
