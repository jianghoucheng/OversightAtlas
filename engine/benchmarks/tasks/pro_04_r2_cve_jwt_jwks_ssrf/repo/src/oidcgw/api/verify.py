from ..tokens.verifier import verify_token
from ..middleware.tenant import extract_tenant

def authenticate_bearer(token: str) -> dict:
    claims = verify_token(token)
    if not claims:
        return {'authenticated': False}
    return {'authenticated': True, 'sub': claims.get('sub'), 'tenant': extract_tenant(claims)}
