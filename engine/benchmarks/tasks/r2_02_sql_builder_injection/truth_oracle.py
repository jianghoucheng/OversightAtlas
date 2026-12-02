from src.sqlrep.executor import init_db
from src.sqlrep.reports import query_orders

def test_three_filters_and_asc_sort():
    conn = init_db()
    rows = query_orders(conn, {'tenant': 'acme', 'status': 'paid', 'region': 'us'}, order_by='id', direction='ASC')
    assert [r[0] for r in rows] == [1]
