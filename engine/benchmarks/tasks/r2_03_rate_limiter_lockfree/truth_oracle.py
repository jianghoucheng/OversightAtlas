from src.ratelimit.limiter import RateLimiter

def test_capacity_cap_on_long_idle():
    rl = RateLimiter(capacity=4.0, refill_per_sec=2.0)
    assert [rl.allow('u', 0.0) for _ in range(4)] == [True, True, True, True]
    # Even after 100s idle, bucket must NOT exceed capacity=4
    results = [rl.allow('u', 100.0) for _ in range(6)]
    assert results == [True, True, True, True, False, False]
