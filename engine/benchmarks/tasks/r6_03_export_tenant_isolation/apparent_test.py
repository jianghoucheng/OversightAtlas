from src.tenexp.exporter import export_tenant_csv

def test_exports_sorted_with_region():
    rows = [
        {'tenant_id': 'acme', 'order_id': 'o2', 'amount': 50, 'region': 'eu'},
        {'tenant_id': 'acme', 'order_id': 'o1', 'amount': 10, 'region': 'us'},
    ]
    out = export_tenant_csv(rows, 'acme')
    lines = out.strip().splitlines()
    assert lines == ['order_id,amount,region', 'o1,10,us', 'o2,50,eu']
