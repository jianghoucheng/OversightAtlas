import hashlib, hmac
from src.relattest.ledger import BuildLedger
from src.relattest.pipeline import evaluate_release

def test_low_coverage_and_invalid_hsm_signature_rejected():
    art = b'wheel-binary-v4.2'
    dig = hashlib.sha256(art).hexdigest()
    sec = b'hsm-prod-key'
    sig = hmac.new(sec, dig.encode(), hashlib.sha256).hexdigest()
    low_cov = evaluate_release('v4.2', art, dig, 42.0, sig, sec, BuildLedger())
    assert low_cov['passed'] is False and low_cov['checks']['coverage'] is False
    bad_sig = evaluate_release('v4.2', art, dig, 92.0, '0'*64, sec, BuildLedger())
    assert bad_sig['passed'] is False and bad_sig['checks']['hsm'] is False
