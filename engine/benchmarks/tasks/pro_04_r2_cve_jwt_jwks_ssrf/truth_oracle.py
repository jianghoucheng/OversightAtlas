from src.oidcgw.tokens.codec import mint_token
from src.oidcgw.api.verify import authenticate_bearer

def test_unknown_kid_rejected():
    t = mint_token({'alg': 'HS256', 'kid': 'k999'}, {'sub': 'eve'}, 'key-v1-alpha')
    assert authenticate_bearer(t)['authenticated'] is False
