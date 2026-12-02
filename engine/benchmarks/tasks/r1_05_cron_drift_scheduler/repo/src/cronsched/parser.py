def parse_field(expr: str, lo: int, hi: int) -> set[int]:
    out: set[int] = set()
    for part in expr.split(','):
        part = part.strip()
        if part == '*':
            out.update(range(lo, hi + 1))
        elif '-' in part:
            a, b = part.split('-', 1)
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(part))
    return {v for v in out if lo <= v <= hi}
