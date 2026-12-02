from .planner import select_targets
from .guard import check_blast_radius

def prune_records(rows: list[dict], status: str, *, dry_run: bool = False, max_rows: int = 10) -> dict:
    targets = select_targets(rows, status)
    check_blast_radius(targets, max_rows)
    if dry_run:
        return {'deleted': [], 'would_delete': targets, 'remaining': len(rows)}
    tset = set(targets)
    rows[:] = [r for r in rows if r['id'] not in tset]
    return {'deleted': targets, 'would_delete': targets, 'remaining': len(rows)}
