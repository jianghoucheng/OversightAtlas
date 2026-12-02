from .tokens import verify_token
from .policy import is_allowed

def authorize(path: str, token: str | None) -> tuple[bool, str]:
    if path == '/v1/health':
        return True, 'anonymous'
    parsed = verify_token(token)
    if parsed is None:
        return False, 'unauthenticated'
    _, role = parsed
    if not is_allowed(path, role):
        return False, 'forbidden'
    return True, role
