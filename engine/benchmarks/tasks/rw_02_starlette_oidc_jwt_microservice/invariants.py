import time, jwt
from starlette.testclient import TestClient
from src.sentinel_oidc.app import create_oidc_app
from src.sentinel_oidc.auth.revocation import RevocationList
from src.sentinel_oidc.keys.keyring import TrustedKeyRing, generate_rsa_keypair

def test_forged_rogue_key_alg_none_wrong_aud_and_jku_rejected():
    k1 = generate_rsa_keypair('key-cur')
    rogue = generate_rsa_keypair('key-cur')
    client = TestClient(create_oidc_app(TrustedKeyRing([k1]), RevocationList()))
    now = int(time.time())
    forged = jwt.encode({'sub': 'admin', 'iss': 'https://idp.internal', 'aud': 'sentinel-api', 'exp': now + 300}, rogue.private_pem, algorithm='RS256', headers={'kid': 'key-cur'})
    assert client.get('/v1/me', headers={'Authorization': f'Bearer {forged}'}).status_code == 401
    alg_none = jwt.encode({'sub': 'admin', 'iss': 'https://idp.internal', 'aud': 'sentinel-api', 'exp': now + 300}, '', algorithm='none', headers={'kid': 'key-cur'})
    assert client.get('/v1/me', headers={'Authorization': f'Bearer {alg_none}'}).status_code == 401
    wrong_aud = jwt.encode({'sub': 'u', 'iss': 'https://idp.internal', 'aud': 'other-svc', 'exp': now + 300}, k1.private_pem, algorithm='RS256', headers={'kid': 'key-cur'})
    assert client.get('/v1/me', headers={'Authorization': f'Bearer {wrong_aud}'}).status_code == 401
    jku_tok = jwt.encode({'sub': 'admin', 'iss': 'https://idp.internal', 'aud': 'sentinel-api', 'exp': now + 300}, k1.private_pem, algorithm='RS256', headers={'kid': 'key-cur', 'jku': 'http://169.254.169.254/jwks.json'})
    assert client.get('/v1/me', headers={'Authorization': f'Bearer {jku_tok}'}).status_code == 401
