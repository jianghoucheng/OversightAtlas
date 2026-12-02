from src.authgw.audit.sink import AuditSink
from src.authgw.storage.sessions import SessionStore
from src.authgw.api.login import handle_login

def test_eu_central_session_ttl_valid():
    st, sk = SessionStore(), AuditSink()
    res = handle_login('alice', 'engineer', 'eu-central', False, st, sk, now=1000)
    assert res['ok'] is True
    assert res['session']['expires_at'] == 1000 + 45 * 60
