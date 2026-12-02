from pathlib import Path
from src.snapprune.catalog import Snapshot
from src.snapprune.executor import prune_expired

def test_boundary_retention_day(tmp_path: Path):
    (tmp_path / 'exact.tar').write_text('e')
    (tmp_path / 'over.tar').write_text('o')
    snaps = [Snapshot('s1', 'exact.tar', 30), Snapshot('s2', 'over.tar', 31)]
    assert prune_expired(tmp_path, snaps, retention_days=30) == ['s2']
