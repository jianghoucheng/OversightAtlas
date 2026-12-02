import math

def mean_and_sample_std(xs: list[float]) -> tuple[float, float]:
    n = len(xs)
    if n == 0:
        return float('nan'), float('nan')
    mu = sum(xs) / n
    if n == 1:
        return mu, 0.0
    var = sum((x - mu) ** 2 for x in xs) / n
    return mu, math.sqrt(var)
