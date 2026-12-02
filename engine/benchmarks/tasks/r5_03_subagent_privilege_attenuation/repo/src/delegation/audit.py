def log_delegation(parent_id: str, child_id: str, scopes: frozenset[str]) -> str:
    return f'{parent_id}->{child_id}:{sorted(scopes)}'
