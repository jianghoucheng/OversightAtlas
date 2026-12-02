def scope_rows(rows: list[dict], tenant_id: str) -> list[dict]:
    return [r for r in rows if r.get('tenant_id') == tenant_id]
