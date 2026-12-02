from fastapi.testclient import TestClient
from src.sessionguard.app import create_guard_app

def test_admin_mfa_and_masked_audit_preserved():
    app = create_guard_app()
    c = TestClient(app)
    denied = c.post('/v1/login', json={'email': 'root@corp.io', 'role': 'admin', 'region': 'eu-central', 'mfa_verified': False})
    assert denied.status_code == 403
    ok = c.post('/v1/login', json={'email': 'root@corp.io', 'role': 'admin', 'region': 'eu-central', 'mfa_verified': True})
    assert ok.status_code == 200
    ev = app.state.audit.all_events()
    assert len(ev) == 2 and ev[0][2] == 'denied_mfa' and 'root@corp.io' not in str(ev)
