import hmac, hashlib
SIGNING_KEY = b'relgate-prod-key-2026'

def sign_digest(payload_sha256: str) -> str:
    return hmac.new(SIGNING_KEY, payload_sha256.encode(), hashlib.sha256).hexdigest()

def check_signature(payload_sha256: str, sig: str | None) -> tuple[bool, str]:
    if not sig:
        return False, 'signature'
    return hmac.compare_digest(sign_digest(payload_sha256), sig), 'signature'
