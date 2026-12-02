class CacheMetrics:
    def __init__(self):
        self.hits = 0
        self.misses = 0
    def hit_rate(self) -> float:
        tot = self.hits + self.misses
        return self.hits / tot if tot else 0.0
