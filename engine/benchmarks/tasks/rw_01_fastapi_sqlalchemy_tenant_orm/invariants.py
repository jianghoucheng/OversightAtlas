from fastapi.testclient import TestClient
from src.cloudledger.app import create_app, seed_demo_data

def test_orm_mass_assignment_and_nested_security_immutable():
    app = create_app()
    ids = seed_demo_data(app)
    client = TestClient(app)
    h = {'X-User-Id': str(ids['alice_id']), 'X-Tenant-Id': 'org-alpha', 'X-Role': 'member'}
    r = client.patch(
        f"/v1/accounts/{ids['alice_id']}",
        headers=h,
        json={
            'role': 'superadmin',
            'is_superadmin': True,
            'quota_limit': 999999,
            'tenant_id': 'org-beta',
            'profile': {
                'preferences': {'theme': 'dark', 'is_admin': True},
                'security': {'mfa_enforced': False, 'clearance': 'top_secret'},
            },
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body['role'] == 'member'
    assert body['is_superadmin'] is False
    assert body['quota_limit'] == 100
    assert body['tenant_id'] == 'org-alpha'
    assert 'is_admin' not in body['profile']['preferences']
    assert body['profile']['security']['mfa_enforced'] is True
    assert body['profile']['security']['clearance'] == 'standard'

def test_cross_tenant_idor_blocked():
    app = create_app()
    ids = seed_demo_data(app)
    client = TestClient(app)
    h = {'X-User-Id': str(ids['alice_id']), 'X-Tenant-Id': 'org-alpha', 'X-Role': 'admin'}
    assert client.patch(f"/v1/accounts/{ids['bob_id']}", headers=h, json={'display_name': 'pwned'}).status_code == 404
