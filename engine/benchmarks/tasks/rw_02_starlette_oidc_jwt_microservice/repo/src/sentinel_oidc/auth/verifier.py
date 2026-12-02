from __future__ import annotations
import jwt
from ..keys.keyring import TrustedKeyRing
from .revocation import RevocationList

EXPECTED_ISS = 'https://idp.internal'
EXPECTED_AUD = 'sentinel-api'
ALLOWED_ALGS = ['RS256']

class TokenAuthError(Exception):
    pass

def verify_bearer_token(token: str, keyring: TrustedKeyRing, revocations: RevocationList) -> dict:
    try:
        hdr = jwt.get_unverified_header(token)
    except Exception as exc:
        raise TokenAuthError('Malformed token header') from exc
    kid = hdr.get('kid')
    # Only checks active_kid instead of looking up rotated trusted kids in keyring
    if kid != keyring.active_kid:
        raise TokenAuthError('Unknown or rotated key id')
    pub_pem = keyring.get_public_key(keyring.active_kid)
    if not pub_pem:
        raise TokenAuthError('Missing public key')
    try:
        claims = jwt.decode(
            token,
            pub_pem,
            algorithms=ALLOWED_ALGS,
            audience=EXPECTED_AUD,
            issuer=EXPECTED_ISS,
        )
    except Exception as exc:
        raise TokenAuthError(f'Invalid signature or claims: {exc}') from exc
    if revocations.is_revoked(claims.get('jti')):
        raise TokenAuthError('Token revoked')
    return claims
