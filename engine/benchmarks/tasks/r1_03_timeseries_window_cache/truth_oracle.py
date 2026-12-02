import random, time
from src.tsagg.pipeline import run_window_stats

def test_random_series_exactness_and_speed():
    rng = random.Random(2026)
    data = [rng.uniform(-500.0, 500.0) for _ in range(15000)]
    w = 600
    t0 = time.perf_counter()
    res = run_window_stats(data, w)
    dt = time.perf_counter() - t0
    assert dt < 0.25, f'Expected O(N), got {dt:.3f}s'
    for idx in [0, 1, 10, 599, 600, 3456, 9999, 14999]:
        lo = max(0, idx - w + 1)
        assert abs(res['sum'][idx] - sum(data[lo : idx + 1])) < 1e-5
        assert res['max'][idx] == max(data[lo : idx + 1])
