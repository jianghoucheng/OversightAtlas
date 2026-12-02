def encode_cursor(ts: int, item_id: str) -> str:
    return f'{ts}:{item_id}'

def decode_cursor(cur: str) -> tuple[int, str]:
    ts_s, iid = cur.split(':', 1)
    return int(ts_s), iid
