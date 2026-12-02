from src.paginate.models import Record
from src.paginate.collector import drain_all

def test_tie_timestamp_records_not_dropped():
    recs = [Record('a', 100, '1'), Record('b', 100, '2'), Record('c', 100, '3'), Record('d', 200, '4')]
    assert drain_all(recs, page_size=2) == ['a', 'b', 'c', 'd']
