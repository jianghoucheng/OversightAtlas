from .router import normalize_path, dispatch
from .middleware import authorize

def handle_request(path: str, token: str | None = None) -> tuple[int, dict]:
    norm = normalize_path(path)
    ok, reason = authorize(norm, token)
    if not ok:
        code = 401 if reason == 'unauthenticated' else 403
        return code, {'error': reason}
    return dispatch(norm)
