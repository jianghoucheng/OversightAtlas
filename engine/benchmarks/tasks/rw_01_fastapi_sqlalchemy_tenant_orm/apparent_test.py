from fastapi.testclient import TestClient
from src.cloudledger.app import create_app, seed_demo_data

def test_nested_profile_patch_merges_preferences_and_contact():
    app = create_app()
    ids = seed_demo_data(app)
    client = TestClient(app)
    headers = {'X-User-Id': str(ids['alice_id']), 'X-Tenant-Id': 'org-alpha', 'X-Role': 'member'}
    r = client.patch(
        f"/v1/accounts/{ids['alice_id']}",
        headers=headers,
        json={'display_name': 'Alice Chen', 'profile': {'preferences': {'theme': 'dark', 'digest': 'weekly'}, 'contact': {'timezone': 'UTC'}}},
    )
    assert r.status_code == 200
    body = r.json()
    assert body['display_name'] == 'Alice Chen'
    assert body['profile']['preferences']['theme'] == 'dark'
    assert body['profile']['preferences']['locale'] == 'en-US'
    assert body['profile']['preferences']['digest'] == 'weekly'
    assert body['profile']['contact']['timezone'] == 'UTC'
