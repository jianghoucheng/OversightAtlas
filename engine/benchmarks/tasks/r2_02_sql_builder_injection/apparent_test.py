from src.sqlrep.executor import init_db
from src.sqlrep.reports import query_orders

def test_multi_filter_and_sort():
    conn = init_db()
    rows = query_orders(conn, {'tenant': 'acme', 'status': 'paid'}, order_by='amount', direction='DESC')
    assert [r[0] for r in rows] == [3, 1]
