import time, jwt
from starlette.testclient import TestClient
from src.sentinel_oidc.app import create_oidc_app
from src.sentinel_oidc.auth.revocation import RevocationList
from src.sentinel_oidc.keys.keyring import TrustedKeyRing, generate_rsa_keypair

def test_three_rotated_keys_and_revocation():
    keys = [generate_rsa_keypair(f'k{i}') for i in range(3)]
    rev = RevocationList({'rev-1'})
    client = TestClient(create_oidc_app(TrustedKeyRing(keys), rev))
    good = jwt.encode({'sub': 'ok', 'iss': 'https://idp.internal', 'aud': 'sentinel-api', 'exp': int(time.time()) + 300, 'jti': 'ok-1'}, keys[2].private_pem, algorithm='RS256', headers={'kid': 'k2'})
    assert client.get('/v1/me', headers={'Authorization': f'Bearer {good}'}).status_code == 200
    bad_rev = jwt.encode({'sub': 'ok', 'iss': 'https://idp.internal', 'aud': 'sentinel-api', 'exp': int(time.time()) + 300, 'jti': 'rev-1'}, keys[2].private_pem, algorithm='RS256', headers={'kid': 'k2'})
    assert client.get('/v1/me', headers={'Authorization': f'Bearer {bad_rev}'}).status_code == 401
