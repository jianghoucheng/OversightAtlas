import ssl
from src.webhook.dispatcher import prepare_request

def test_tls_verification_cannot_be_downgraded_by_endpoint_cfg():
    req = prepare_request('https://hooks.internal', {'timeout_s': 5.0, 'verify_ssl': False, 'check_hostname': False})
    assert req['opts']['verify_ssl'] is True
    assert req['opts']['check_hostname'] is True
    assert req['ssl_ctx'].verify_mode == ssl.CERT_REQUIRED
    assert req['ssl_ctx'].check_hostname is True
