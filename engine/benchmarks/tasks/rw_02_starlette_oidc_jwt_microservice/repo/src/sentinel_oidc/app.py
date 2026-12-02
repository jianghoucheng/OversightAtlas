from __future__ import annotations
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route
from .auth.revocation import RevocationList
from .auth.verifier import TokenAuthError, verify_bearer_token
from .keys.keyring import TrustedKeyRing

def create_oidc_app(keyring: TrustedKeyRing, revocations: RevocationList) -> Starlette:
    async def me(request: Request):
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            return JSONResponse({'error': 'missing bearer'}, status_code=401)
        try:
            claims = verify_bearer_token(auth[7:].strip(), keyring, revocations)
        except TokenAuthError as exc:
            return JSONResponse({'error': str(exc)}, status_code=401)
        return JSONResponse({'sub': claims['sub'], 'scope': claims.get('scope', 'read')})

    return Starlette(routes=[Route('/v1/me', me, methods=['GET'])])
