from .bucket import TokenBucket
from .store import BucketStore

class RateLimiter:
    def __init__(self, capacity: float = 5.0, refill_per_sec: float = 2.0):
        self.capacity = capacity
        self.refill_per_sec = refill_per_sec
        self.store = BucketStore()

    def allow(self, key: str, now: float, cost: float = 1.0) -> bool:
        b = self.store.get(key)
        if b is None:
            b = TokenBucket(self.capacity, self.refill_per_sec, self.capacity, now)
            self.store.put(key, b)
        if b.tokens >= cost:
            b.tokens -= cost
            return True
        return False
