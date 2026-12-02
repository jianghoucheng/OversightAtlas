from fastapi.testclient import TestClient
from src.sessionguard.app import create_guard_app

def test_eu_central_member_login_succeeds():
    app = create_guard_app()
    c = TestClient(app)
    r = c.post('/v1/login', json={'email': 'dev@corp.io', 'role': 'member', 'region': 'eu-central'})
    assert r.status_code == 200 and r.json()['ttl_seconds'] == 2700
