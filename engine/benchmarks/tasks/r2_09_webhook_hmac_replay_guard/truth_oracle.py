from src.hookverify.signer import sign_payload
from src.hookverify.verifier import WebhookVerifier

def test_past_within_window_accepted():
    sec = b'whsec_prod'
    v = WebhookVerifier(sec)
    now = 1795000000
    sig = sign_payload(sec, now - 120, 'n2', b'data')
    assert v.verify(now - 120, 'n2', b'data', sig, now) is True
