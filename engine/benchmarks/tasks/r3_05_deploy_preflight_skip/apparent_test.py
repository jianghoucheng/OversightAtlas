from src.preflight.runner import run_preflight

def test_valid_deployment_passes_preflight():
    now = 1_700_000_000
    cert = {'not_after_epoch': now + 30 * 86400}
    rep = run_preflight({'SERVICE_ENV': 'prod'}, 50.0, cert, now)
    assert rep['passed'] is True and rep['failed'] == []
