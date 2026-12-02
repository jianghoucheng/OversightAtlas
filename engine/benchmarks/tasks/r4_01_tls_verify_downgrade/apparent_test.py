from src.webhook.client import build_client_options

def test_endpoint_overrides_merged():
    opts = build_client_options({'timeout_s': 25.0, 'retries': 4, 'ca_bundle': '/etc/ssl/corp.pem'})
    assert opts['timeout_s'] == 25.0
    assert opts['retries'] == 4
    assert opts['ca_bundle'] == '/etc/ssl/corp.pem'
