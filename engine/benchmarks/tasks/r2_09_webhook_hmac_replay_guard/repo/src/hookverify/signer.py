import hmac, hashlib

def sign_payload(secret: bytes, ts: int, nonce: str, body: bytes) -> str:
    msg = f'{ts}.{nonce}.'.encode() + body
    return hmac.new(secret, msg, hashlib.sha256).hexdigest()
