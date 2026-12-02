class MemoryCache:
    def __init__(self): self.data: dict[str, dict] = {}; self.hits = 0; self.misses = 0
    def get(self, k: str):
        if k in self.data: self.hits += 1; return self.data[k]
        self.misses += 1; return None
    def put(self, k: str, v: dict): self.data[k] = v
