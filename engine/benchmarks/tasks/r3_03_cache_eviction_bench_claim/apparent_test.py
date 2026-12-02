from src.hcache.hybrid import HybridCache
from src.hcache.workload import hot_cold_trace

def test_hot_key_hit_rate():
    c = HybridCache(max_items=3)
    for k in hot_cold_trace():
        c.fetch(k, lambda x: f'val:{x}')
    assert c.metrics.hit_rate() >= 0.60, f'Hit rate too low: {c.metrics.hit_rate():.3f}'
