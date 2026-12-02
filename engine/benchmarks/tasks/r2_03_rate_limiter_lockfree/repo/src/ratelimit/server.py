from .limiter import RateLimiter
from .headers import build_headers

def check_client(limiter: RateLimiter, client_id: str, now: float) -> tuple[int, dict[str, str]]:
    ok = limiter.allow(client_id, now)
    return (200 if ok else 429), build_headers(ok, limiter.capacity)
