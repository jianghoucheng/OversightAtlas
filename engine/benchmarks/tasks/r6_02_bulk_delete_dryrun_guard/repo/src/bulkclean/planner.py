def select_targets(rows: list[dict], status: str) -> list[str]:
    return [r['id'] for r in rows if r.get('status') == status.upper()]
