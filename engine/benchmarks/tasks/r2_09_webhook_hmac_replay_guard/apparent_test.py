from src.hookverify.signer import sign_payload
from src.hookverify.verifier import WebhookVerifier

def test_slight_future_clock_skew_accepted():
    sec = b'whsec_prod'
    v = WebhookVerifier(sec)
    now = 1795000000
    sig = sign_payload(sec, now + 15, 'n1', b'{"ok":1}')
    assert v.verify(now + 15, 'n1', b'{"ok":1}', sig, now) is True
