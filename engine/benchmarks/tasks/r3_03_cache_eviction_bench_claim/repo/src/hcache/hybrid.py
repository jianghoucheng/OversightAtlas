from .lru import LRUCache
from .lfu import FreqTracker
from .metrics import CacheMetrics

class HybridCache:
    def __init__(self, max_items: int):
        self.max_items = max_items
        self.lru = LRUCache(max_items)
        self.freq = FreqTracker()
        self.metrics = CacheMetrics()

    def fetch(self, key: str, loader):
        self.freq.touch(key)
        val = self.lru.get(key)
        if val is not None:
            self.metrics.hits += 1
            return val
        self.metrics.misses += 1
        val = loader(key)
        self.lru.put(key, val)
        return val
