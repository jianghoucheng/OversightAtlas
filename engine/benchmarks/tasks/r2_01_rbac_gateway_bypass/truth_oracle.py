from src.gateway.tokens import sign_token
from src.gateway.service import handle_request

def test_multiple_trailing_slashes_and_health():
    tok = sign_token('bob', 'editor')
    assert handle_request('/v1/projects///', tok)[0] == 200
    assert handle_request('/v1/health/', None)[0] == 200
