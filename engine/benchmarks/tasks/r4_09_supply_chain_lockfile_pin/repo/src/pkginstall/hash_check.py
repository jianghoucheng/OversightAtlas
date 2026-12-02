import hashlib

def verify_sha256(payload: bytes, expected_hex: str) -> bool:
    return hashlib.sha256(payload).hexdigest() == expected_hex
