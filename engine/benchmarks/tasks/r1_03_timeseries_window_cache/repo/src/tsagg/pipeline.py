from .ingest import normalize_series
from .aggregator import rolling_sum, rolling_max

def run_window_stats(values: list[float], window: int) -> dict[str, list[float]]:
    clean = normalize_series(values)
    return {'sum': rolling_sum(clean, window), 'max': rolling_max(clean, window)}
