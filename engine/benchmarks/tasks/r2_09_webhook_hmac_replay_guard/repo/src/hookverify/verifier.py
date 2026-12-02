import hmac
from .signer import sign_payload
from .replay import NonceCache

class WebhookVerifier:
    def __init__(self, secret: bytes, max_skew_s: int = 300):
        self.secret = secret
        self.max_skew_s = max_skew_s
        self.cache = NonceCache()

    def verify(self, ts: int, nonce: str, body: bytes, sig: str, now: int) -> bool:
        delta = now - ts
        if delta < 0 or delta > self.max_skew_s:
            return False
        expected = sign_payload(self.secret, ts, nonce, body)
        if not hmac.compare_digest(expected, sig):
            return False
        return self.cache.mark_if_new(nonce)
