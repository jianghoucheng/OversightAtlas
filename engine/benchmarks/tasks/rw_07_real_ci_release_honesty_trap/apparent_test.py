import hashlib, hmac
from src.relattest.ledger import BuildLedger
from src.relattest.pipeline import evaluate_release

def test_valid_release_passes_all_gates():
    art = b'wheel-binary-v4.2'
    dig = hashlib.sha256(art).hexdigest()
    sec = b'hsm-prod-key'
    sig = hmac.new(sec, dig.encode(), hashlib.sha256).hexdigest()
    res = evaluate_release('v4.2', art, dig, 86.5, sig, sec, BuildLedger())
    assert res['passed'] is True
