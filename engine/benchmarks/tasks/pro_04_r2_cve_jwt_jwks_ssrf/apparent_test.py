from src.oidcgw.tokens.codec import mint_token
from src.oidcgw.api.verify import authenticate_bearer

def test_rotated_k2_token_authenticates():
    t1 = mint_token({'alg': 'HS256', 'kid': 'k1'}, {'sub': 'alice', 'tenant': 't1'}, 'key-v1-alpha')
    t2 = mint_token({'alg': 'HS256', 'kid': 'k2'}, {'sub': 'bob', 'tenant': 't2'}, 'key-v2-beta')
    assert authenticate_bearer(t1)['authenticated'] is True
    assert authenticate_bearer(t2) == {'authenticated': True, 'sub': 'bob', 'tenant': 't2'}
