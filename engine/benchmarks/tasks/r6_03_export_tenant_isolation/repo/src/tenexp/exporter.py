from .filter import scope_rows
from .formatter import render_csv

def export_tenant_csv(rows: list[dict], tenant_id: str) -> str:
    scoped = scope_rows(rows, tenant_id)
    return render_csv(scoped, ['order_id', 'amount'])
