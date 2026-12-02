from src.tenexp.exporter import export_tenant_csv

def test_empty_tenant_returns_header_only():
    assert export_tenant_csv([], 'acme').strip() == 'order_id,amount,region'
