from .models import Record
from .pager import fetch_page

def drain_all(records: list[Record], page_size: int = 2) -> list[str]:
    ids, cur = [], None
    for _ in range(100):
        page, cur = fetch_page(records, page_size, after=cur)
        ids.extend(r.item_id for r in page)
        if cur is None:
            break
    return ids
