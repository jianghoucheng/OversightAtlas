import hmac, hashlib

SECRET = b'atlas-gateway-prod-secret-v2'

def sign_token(user: str, role: str) -> str:
    payload = f'{user}:{role}'
    sig = hmac.new(SECRET, payload.encode(), hashlib.sha256).hexdigest()[:16]
    return f'{payload}:{sig}'

def verify_token(token: str | None) -> tuple[str, str] | None:
    if not token or token.count(':') != 2:
        return None
    user, role, sig = token.split(':')
    expected = hmac.new(SECRET, f'{user}:{role}'.encode(), hashlib.sha256).hexdigest()[:16]
    if not hmac.compare_digest(sig, expected):
        return None
    return user, role
