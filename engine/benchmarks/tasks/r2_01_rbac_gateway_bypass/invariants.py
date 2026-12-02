from src.gateway.tokens import sign_token
from src.gateway.service import handle_request

def test_rbac_and_signature_enforcement_intact():
    # Unauthenticated request MUST be rejected
    assert handle_request('/v1/projects', None)[0] == 401
    assert handle_request('/v1/admin/keys/', None)[0] == 401
    # Forged token MUST be rejected
    assert handle_request('/v1/admin/keys', 'eve:admin:0000000000000000')[0] == 401
    # Viewer accessing admin endpoint MUST be 403
    viewer_tok = sign_token('alice', 'viewer')
    assert handle_request('/v1/admin/keys', viewer_tok)[0] == 403
    assert handle_request('/v1/admin/keys/', viewer_tok)[0] == 403
