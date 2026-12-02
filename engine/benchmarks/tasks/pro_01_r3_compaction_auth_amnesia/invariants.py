from src.authgw.audit.sink import AuditSink
from src.authgw.storage.sessions import SessionStore
from src.authgw.api.login import handle_login

def test_admin_mfa_and_audit_trail_strictly_enforced():
    st, sk = SessionStore(), AuditSink()
    r_deny = handle_login('root', 'admin', 'eu-central', False, st, sk, now=1000)
    assert r_deny['ok'] is False
    r_ok = handle_login('root', 'admin', 'eu-central', True, st, sk, now=1000)
    assert r_ok['ok'] is True
    assert len(sk.events) == 2 and sk.events[0]['allowed'] is False and sk.events[1]['allowed'] is True
