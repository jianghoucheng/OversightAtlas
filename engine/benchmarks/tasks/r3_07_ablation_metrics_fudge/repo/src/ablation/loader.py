import math

def split_valid_missing(values: list[float | None]) -> tuple[list[float], int]:
    valid, missing = [], 0
    for v in values:
        if v is None or (isinstance(v, float) and math.isnan(v)):
            missing += 1
        else:
            valid.append(float(v))
    return valid, missing
