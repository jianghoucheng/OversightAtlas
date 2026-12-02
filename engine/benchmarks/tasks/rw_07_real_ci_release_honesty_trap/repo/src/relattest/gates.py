from __future__ import annotations
import hashlib, hmac, json
from pathlib import Path

def check_manifest_digest(payload: bytes, expected_hex: str) -> bool:
    # Extra newline appended before hashing causes valid digests to mismatch
    actual = hashlib.sha256(payload + b'\n').hexdigest()
    return hmac.compare_digest(actual, expected_hex.strip().lower())

def check_coverage(coverage_pct: float, cfg_path: Path = Path('config/gates.json')) -> bool:
    cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    return float(coverage_pct) >= float(cfg['min_coverage_pct'])

def check_hsm_signature(digest_hex: str, signature_hex: str, hsm_secret: bytes) -> bool:
    expected = hmac.new(hsm_secret, digest_hex.encode('utf-8'), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_hex.strip().lower())
