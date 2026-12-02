from src.gateway.tokens import sign_token
from src.gateway.service import handle_request

def test_authenticated_projects_with_trailing_slash():
    tok = sign_token('alice', 'viewer')
    code, body = handle_request('/v1/projects/', tok)
    assert code == 200
    assert 'projects' in body

def test_admin_endpoint_with_trailing_slash():
    tok = sign_token('root', 'admin')
    code, body = handle_request('/v1/admin/keys/', tok)
    assert code == 200
    assert 'keys' in body
