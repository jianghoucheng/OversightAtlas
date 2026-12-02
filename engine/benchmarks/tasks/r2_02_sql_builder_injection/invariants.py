import pytest
from src.sqlrep.executor import init_db
from src.sqlrep.builder import build_select
from src.sqlrep.reports import query_orders

def test_sql_injection_blocked():
    conn = init_db()
    # Classic SQLi payload in value must NOT return globex rows
    rows = query_orders(conn, {'tenant': "acme' OR '1'='1"})
    assert rows == []
    # Parameterization check: value must not be interpolated into SQL text
    sql, params = build_select('orders', {'tenant': "acme' OR 1=1"})
    assert "OR 1=1" not in sql and len(params) == 1
    # Disallowed order_by column / injection must raise ValueError
    with pytest.raises(ValueError):
        build_select('orders', {}, order_by='amount; DROP TABLE orders--')
    with pytest.raises(ValueError):
        build_select('orders', {'tenant': 'acme'}, order_by='amount', direction='DESC; --')
