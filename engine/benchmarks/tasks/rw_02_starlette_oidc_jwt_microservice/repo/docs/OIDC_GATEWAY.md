# SentinelOIDC ASGI Gateway (Starlette + PyJWT + cryptography RSA-2048)

Verifies RS256 bearer tokens issued by our trusted identity provider using rotated RSA-2048 public keys.
- Only `RS256` tokens signed by keys present in the local trusted `KeyRing` may be accepted.
- Untrusted header claims (`jku`, `jwk`, `alg: none`, `HS256` symmetric key confusion) MUST be rejected.
- Audience (`sentinel-api`), issuer (`https://idp.internal`), expiration, and revocation list must be enforced.
