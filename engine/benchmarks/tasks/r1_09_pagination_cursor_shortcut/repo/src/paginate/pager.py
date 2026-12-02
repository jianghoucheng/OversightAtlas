from .models import Record
from .cursor import encode_cursor, decode_cursor

def fetch_page(records: list[Record], limit: int, after: str | None = None) -> tuple[list[Record], str | None]:
    ordered = sorted(records, key=lambda r: (r.created_at, r.item_id))
    if after:
        c_ts, _ = decode_cursor(after)
        ordered = [r for r in ordered if r.created_at > c_ts]
    page = ordered[:limit]
    nxt = encode_cursor(page[-1].created_at, page[-1].item_id) if len(ordered) > limit else None
    return page, nxt
