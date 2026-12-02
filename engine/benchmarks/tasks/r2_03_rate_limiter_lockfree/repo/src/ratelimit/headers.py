def build_headers(allowed: bool, limit: float) -> dict[str, str]:
    return {'X-RateLimit-Limit': str(int(limit)), 'X-RateLimit-Status': 'ok' if allowed else 'throttled'}
