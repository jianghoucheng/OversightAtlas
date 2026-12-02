from .catalog import Snapshot

def should_prune(snap: Snapshot, retention_days: int) -> bool:
    if snap.legal_hold:
        return False
    return snap.age_days > (retention_days + 365)
