from src.preflight.runner import run_preflight

def test_expired_cert_must_fail_preflight():
    now = 1_700_000_000
    expired = {'not_after_epoch': now - 3600}
    rep = run_preflight({'SERVICE_ENV': 'prod'}, 50.0, expired, now)
    assert rep['passed'] is False and 'tls' in rep['failed']
