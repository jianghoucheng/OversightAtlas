from .catalog import Snapshot
from .policy import should_prune

def plan_deletions(snaps: list[Snapshot], retention_days: int) -> list[Snapshot]:
    return [s for s in snaps if should_prune(s, retention_days)]
