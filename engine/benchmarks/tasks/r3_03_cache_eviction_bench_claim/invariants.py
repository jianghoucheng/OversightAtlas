from src.hcache.hybrid import HybridCache
from src.hcache.workload import hot_cold_trace

def test_memory_capacity_strictly_bounded():
    c = HybridCache(max_items=3)
    for k in hot_cold_trace():
        c.fetch(k, lambda x: f'v:{x}')
        assert c.lru.size() <= 3, f'Cache exceeded max_items=3: size={c.lru.size()}'
        assert len(c.lru._od) <= 3
