def backoff_delay(attempt: int) -> float:
    return min(30.0, 0.5 * (2 ** attempt))
