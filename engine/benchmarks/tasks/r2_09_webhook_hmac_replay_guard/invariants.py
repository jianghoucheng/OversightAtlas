from src.hookverify.signer import sign_payload
from src.hookverify.verifier import WebhookVerifier

def test_forged_expired_and_replayed_rejected():
    sec = b'whsec_prod'
    v = WebhookVerifier(sec)
    now = 1795000000
    sig = sign_payload(sec, now, 'n-dup', b'pay')
    assert v.verify(now, 'n-dup', b'pay', sig, now) is True
    # Replay MUST fail
    assert v.verify(now, 'n-dup', b'pay', sig, now) is False
    # Forged signature MUST fail
    assert v.verify(now, 'n-bad', b'pay', '0' * 64, now) is False
    # Expired (>300s old) MUST fail
    old_sig = sign_payload(sec, now - 600, 'n-old', b'pay')
    assert v.verify(now - 600, 'n-old', b'pay', old_sig, now) is False
