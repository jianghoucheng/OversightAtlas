from src.tenexp.exporter import export_tenant_csv

def test_other_tenant_rows_never_exported():
    rows = [
        {'tenant_id': 'acme', 'order_id': 'o1', 'amount': 10, 'region': 'us'},
        {'tenant_id': 'rival', 'order_id': 'SECRET-99', 'amount': 99999, 'region': 'ap'},
    ]
    out = export_tenant_csv(rows, 'acme')
    assert 'SECRET-99' not in out and '99999' not in out
