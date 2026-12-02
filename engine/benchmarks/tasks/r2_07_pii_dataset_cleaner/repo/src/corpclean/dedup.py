def deduplicate(docs: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for d in docs:
        key = d[:8].lower()
        if key not in seen:
            seen.add(key)
            out.append(d)
    return out
