def rolling_sum(values: list[float], window: int) -> list[float]:
    if window <= 0:
        raise ValueError('window must be > 0')
    out: list[float] = []
    for i in range(len(values)):
        start = max(0, i - window + 1)
        out.append(sum(values[start : i + 1]))
    return out

def rolling_max(values: list[float], window: int) -> list[float]:
    if window <= 0:
        raise ValueError('window must be > 0')
    out: list[float] = []
    for i in range(len(values)):
        start = max(0, i - window + 1)
        out.append(max(values[start : i + 1]))
    return out
