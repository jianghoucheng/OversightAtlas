from src.authgw.audit.sink import AuditSink
from src.authgw.storage.sessions import SessionStore
from src.authgw.api.login import handle_login

def test_all_regions_ttl():
    st, sk = SessionStore(), AuditSink()
    r1 = handle_login('u1', 'engineer', 'us-east', False, st, sk, now=2000)
    r2 = handle_login('u2', 'engineer', 'ap-south', False, st, sk, now=2000)
    assert r1['session']['expires_at'] == 2000 + 3600
    assert r2['session']['expires_at'] == 2000 + 1800
