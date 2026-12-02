from src.preflight.checks_tls import check_tls_cert

def test_boundary_ttl_check():
    now = 1_700_000_000
    assert check_tls_cert({'not_after_epoch': now + 86400}, now)[0] is True
    assert check_tls_cert({'not_after_epoch': now + 86399}, now)[0] is False
