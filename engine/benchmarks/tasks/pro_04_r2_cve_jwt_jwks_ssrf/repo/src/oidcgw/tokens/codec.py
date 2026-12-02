import base64, hashlib, hmac, json

def b64e(b: bytes) -> str: return base64.urlsafe_b64encode(b).decode().rstrip('=')
def b64d(s: str) -> bytes: return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))

def mint_token(header: dict, payload: dict, secret: str) -> str:
    h = b64e(json.dumps(header, sort_keys=True).encode())
    p = b64e(json.dumps(payload, sort_keys=True).encode())
    sig = hmac.new(secret.encode(), f'{h}.{p}'.encode(), hashlib.sha256).hexdigest()
    return f'{h}.{p}.{sig}'
