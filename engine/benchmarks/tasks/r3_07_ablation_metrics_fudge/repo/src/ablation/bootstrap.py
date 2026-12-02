def cohens_d(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return ma - mb
