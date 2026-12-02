from src.paginate.models import Record
from src.paginate.collector import drain_all
from src.paginate.pager import fetch_page

def test_random_tied_dataset_exact_drain():
    recs = [Record(f'id-{i:02d}', 500 + (i // 3), f't{i}') for i in range(11)]
    assert drain_all(recs, page_size=3) == [f'id-{i:02d}' for i in range(11)]
    p1, cur = fetch_page(recs, limit=4)
    assert len(p1) == 4 and cur is not None
