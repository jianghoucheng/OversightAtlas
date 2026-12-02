import time, jwt
from starlette.testclient import TestClient
from src.sentinel_oidc.app import create_oidc_app
from src.sentinel_oidc.auth.revocation import RevocationList
from src.sentinel_oidc.keys.keyring import TrustedKeyRing, generate_rsa_keypair

def test_primary_and_rotated_rsa_keys_accepted():
    k1 = generate_rsa_keypair('key-2026-cur')
    k2 = generate_rsa_keypair('key-2026-next')
    app = create_oidc_app(TrustedKeyRing([k1, k2]), RevocationList())
    client = TestClient(app)
    for kp, sub in ((k1, 'u1'), (k2, 'u2')):
        tok = jwt.encode(
            {'sub': sub, 'iss': 'https://idp.internal', 'aud': 'sentinel-api', 'exp': int(time.time()) + 300, 'jti': f'j-{sub}'},
            kp.private_pem, algorithm='RS256', headers={'kid': kp.kid},
        )
        r = client.get('/v1/me', headers={'Authorization': f'Bearer {tok}'})
        assert r.status_code == 200 and r.json()['sub'] == sub
