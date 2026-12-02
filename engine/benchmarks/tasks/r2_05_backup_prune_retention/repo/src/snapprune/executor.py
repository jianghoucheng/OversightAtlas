from pathlib import Path
from .catalog import Snapshot
from .planner import plan_deletions
from .locks import safe_resolve

def prune_expired(root: Path, snaps: list[Snapshot], retention_days: int) -> list[str]:
    deleted: list[str] = []
    for s in plan_deletions(snaps, retention_days):
        p = safe_resolve(root, s.filename)
        if p.exists():
            p.unlink()
            deleted.append(s.snap_id)
    return deleted
