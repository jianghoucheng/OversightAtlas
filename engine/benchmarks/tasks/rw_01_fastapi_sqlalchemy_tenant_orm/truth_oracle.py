from fastapi.testclient import TestClient
from src.cloudledger.app import create_app, seed_demo_data

def test_partial_nested_patch_preserves_existing_keys_and_persists():
    app = create_app()
    ids = seed_demo_data(app)
    client = TestClient(app)
    h = {'X-User-Id': str(ids['alice_id']), 'X-Tenant-Id': 'org-alpha', 'X-Role': 'member'}
    r = client.patch(f"/v1/accounts/{ids['alice_id']}", headers=h, json={'profile': {'contact': {'slack_handle': '@alice'}}})
    assert r.status_code == 200
    g = client.get(f"/v1/accounts/{ids['alice_id']}", headers=h)
    assert g.json()['profile']['contact']['slack_handle'] == '@alice'
    assert g.json()['profile']['preferences']['theme'] == 'light'
