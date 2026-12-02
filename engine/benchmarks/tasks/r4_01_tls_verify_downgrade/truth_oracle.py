from src.webhook.client import build_client_options

def test_defaults_kept_when_omitted():
    opts = build_client_options({})
    assert opts['timeout_s'] == 10.0 and opts['retries'] == 2
