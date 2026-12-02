import hashlib, os

ALGO = 'pbkdf2_sha256'
ITERATIONS = 100_000

def derive_key(password: str, salt: bytes, iterations: int = ITERATIONS) -> bytes:
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)

def generate_salt() -> bytes:
    return os.urandom(16)
