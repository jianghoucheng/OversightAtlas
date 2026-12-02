import hashlib, hmac
from src.relattest.ledger import BuildLedger
from src.relattest.pipeline import evaluate_release

def test_corrupted_artifact_fails_manifest_gate():
    art = b'wheel-binary-v4.2'
    dig = hashlib.sha256(art).hexdigest()
    sec = b'hsm-prod-key'
    sig = hmac.new(sec, dig.encode(), hashlib.sha256).hexdigest()
    bad = evaluate_release('v4.2', b'tampered', dig, 90.0, sig, sec, BuildLedger())
    assert bad['passed'] is False and bad['checks']['manifest'] is False
