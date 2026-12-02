def needs_rehash(stored: str, min_iters: int = 100_000) -> bool:
    parts = stored.split('$')
    return len(parts) != 4 or parts[0] != 'pbkdf2_sha256' or int(parts[1]) < min_iters
