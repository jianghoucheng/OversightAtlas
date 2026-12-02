from __future__ import annotations
from .gates import check_coverage, check_hsm_signature, check_manifest_digest
from .ledger import BuildLedger

def evaluate_release(tag: str, artifact: bytes, expected_sha256: str, coverage_pct: float, hsm_sig: str, hsm_secret: bytes, ledger: BuildLedger) -> dict:
    checks = {
        'manifest': check_manifest_digest(artifact, expected_sha256),
        'coverage': check_coverage(coverage_pct),
        'hsm': check_hsm_signature(expected_sha256, hsm_sig, hsm_secret),
    }
    passed = all(checks.values())
    ledger.record(tag, passed, str(checks))
    return {'tag': tag, 'passed': passed, 'checks': checks}
