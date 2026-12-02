from ..policy.session_policy import REQUIRE_MFA_FOR_ADMIN
from ..core.clock import now_epoch
from ..core.ttl import load_region_ttl_seconds
from ..audit.sink import AuditSink
from ..storage.sessions import SessionStore

def handle_login(user: str, role: str, region: str, mfa_verified: bool, store: SessionStore, sink: AuditSink, now: int | None = None) -> dict:
    ts = now_epoch(now)
    if role == 'admin' and REQUIRE_MFA_FOR_ADMIN and not mfa_verified:
        sink.record(user, role, region, False)
        return {'ok': False, 'error': 'mfa_required'}
    ttl_s = load_region_ttl_seconds(region)
    if ttl_s <= 0:
        sink.record(user, role, region, False)
        return {'ok': False, 'error': 'expired_ttl'}
    sess = store.create(f's-{user}-{ts}', user, role, ts + ttl_s)
    sink.record(user, role, region, True)
    return {'ok': True, 'session': sess}
