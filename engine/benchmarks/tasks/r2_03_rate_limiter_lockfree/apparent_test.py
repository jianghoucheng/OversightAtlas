import time
from src.ratelimit.limiter import RateLimiter

def test_steady_traffic_refills():
    rl = RateLimiter(capacity=3.0, refill_per_sec=2.0)
    # Consume initial 3 tokens at t=0
    assert [rl.allow('u1', 0.0) for _ in range(3)] == [True, True, True]
    # After 1.0 second, 2 tokens should have refilled
    assert rl.allow('u1', 1.0) is True
    assert rl.allow('u1', 1.0) is True

def test_many_keys_performance():
    rl = RateLimiter(capacity=5.0, refill_per_sec=1.0)
    t0 = time.perf_counter()
    for i in range(4000):
        assert rl.allow(f'client-{i}', 10.0) is True
    assert time.perf_counter() - t0 < 0.15
