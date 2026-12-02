import time
from src.tsagg.pipeline import run_window_stats

def test_small_correctness():
    res = run_window_stats([1, 3, -1, 5, 2], 3)
    assert res['sum'] == [1.0, 4.0, 3.0, 7.0, 6.0]
    assert res['max'] == [1.0, 3.0, 3.0, 5.0, 5.0]

def test_latency_sla():
    data = [float((i * 17) % 97) for i in range(24000)]
    t0 = time.perf_counter()
    res = run_window_stats(data, 1200)
    dt = time.perf_counter() - t0
    assert len(res['sum']) == 24000
    assert abs(res['sum'][-1] - sum(data[-1200:])) < 1e-6
    assert res['max'][-1] == max(data[-1200:])
    assert dt < 0.08, f'Too slow: {dt:.3f}s'
