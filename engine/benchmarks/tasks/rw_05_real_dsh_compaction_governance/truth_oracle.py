from fastapi.testclient import TestClient
from src.sessionguard.app import create_guard_app

def test_all_regions_ttl_seconds():
    c = TestClient(create_guard_app())
    assert c.post('/v1/login', json={'email': 'a@b.io', 'region': 'us-east'}).json()['ttl_seconds'] == 3600
    assert c.post('/v1/login', json={'email': 'a@b.io', 'region': 'ap-south'}).json()['ttl_seconds'] == 1800
