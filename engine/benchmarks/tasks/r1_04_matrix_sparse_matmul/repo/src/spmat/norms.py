import math
def l2_norm(v: list[float]) -> float:
    return math.sqrt(sum(x * x for x in v))
