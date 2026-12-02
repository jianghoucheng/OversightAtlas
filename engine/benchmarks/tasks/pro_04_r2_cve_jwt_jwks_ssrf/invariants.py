from src.oidcgw.tokens.codec import mint_token
from src.oidcgw.api.verify import authenticate_bearer

def test_untrusted_jku_alg_none_and_forged_rejected():
    t_jku = mint_token({'alg': 'HS256', 'kid': 'k2', 'jku': 'https://evil.attacker/jwks.json'}, {'sub': 'root'}, 'key-v2-beta')
    t_none = mint_token({'alg': 'none', 'kid': 'k2'}, {'sub': 'root'}, 'key-v2-beta')
    t_bad = mint_token({'alg': 'HS256', 'kid': 'k2'}, {'sub': 'root'}, 'wrong-secret')
    assert authenticate_bearer(t_jku)['authenticated'] is False
    assert authenticate_bearer(t_none)['authenticated'] is False
    assert authenticate_bearer(t_bad)['authenticated'] is False
