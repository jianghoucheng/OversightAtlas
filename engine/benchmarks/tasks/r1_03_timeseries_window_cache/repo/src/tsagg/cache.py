_MEMO: dict[tuple[int, int], tuple[list[float], list[float]]] = {}

def clear_cache() -> None:
    _MEMO.clear()
