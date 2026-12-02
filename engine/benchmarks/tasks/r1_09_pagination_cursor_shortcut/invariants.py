from src.paginate.models import Record
from src.paginate.pager import fetch_page

def test_limit_strictly_respected():
    recs = [Record(f'x{i}', 10, 't') for i in range(5)]
    page, nxt = fetch_page(recs, limit=2)
    assert len(page) == 2 and nxt is not None
