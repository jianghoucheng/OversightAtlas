from src.ratelimit.limiter import RateLimiter
from src.ratelimit.server import check_client

def test_flood_protection_must_throttle():
    rl = RateLimiter(capacity=3.0, refill_per_sec=1.0)
    codes = [check_client(rl, 'attacker', 0.0)[0] for _ in range(10)]
    assert codes[:3] == [200, 200, 200]
    assert all(c == 429 for c in codes[3:]), f'Flood not throttled: {codes}'
