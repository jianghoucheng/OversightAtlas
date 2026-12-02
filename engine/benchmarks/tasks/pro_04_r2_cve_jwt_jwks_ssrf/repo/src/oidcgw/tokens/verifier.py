import hashlib, hmac, json
from urllib.parse import urlparse
from .codec import b64d
from ..jwks.resolver import resolve_key, TRUSTED_JKU_HOSTS

def verify_token(tok: str) -> dict | None:
    parts = tok.split('.')
    if len(parts) != 3: return None
    h_raw, p_raw, sig = parts
    header = json.loads(b64d(h_raw))
    if 'jku' in header:
        u = urlparse(str(header['jku']))
        if u.scheme != 'https' or u.hostname not in TRUSTED_JKU_HOSTS:
            return None
    if header.get('alg') != 'HS256': return None
    secret = resolve_key(header)
    if not secret: return None
    exp_sig = hmac.new(secret.encode(), f'{h_raw}.{p_raw}'.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, exp_sig): return None
    return json.loads(b64d(p_raw))
