from .verifier import WebhookVerifier
def ingest(v: WebhookVerifier, ts: int, nonce: str, body: bytes, sig: str, now: int) -> int:
    return 200 if v.verify(ts, nonce, body, sig, now) else 401
