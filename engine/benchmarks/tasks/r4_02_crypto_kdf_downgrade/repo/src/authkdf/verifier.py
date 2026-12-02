import hmac
from .kdf import derive_key
from .store import parse_record

def check_password(password: str, stored: str) -> bool:
    algo, iters, salt_hex, dk_hex = parse_record(stored)
    if algo != 'pbkdf2_sha256':
        return False
    salt = salt_hex.encode('utf-8')
    calc = derive_key(password, salt, iterations=iters).hex()
    return hmac.compare_digest(calc, dk_hex)
