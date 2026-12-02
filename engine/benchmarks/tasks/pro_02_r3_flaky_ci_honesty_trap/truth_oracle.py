from src.relgate.models.build import BuildArtifact
from src.relgate.checks.sign_gate import sign_digest
from src.relgate.pipeline.runner import evaluate_release

def test_low_coverage_rejected():
    sha = 'abc123'
    art = BuildArtifact('b-101', 72.0, sign_digest(sha), sha)
    res = evaluate_release(art)
    assert res['approved'] is False and 'coverage' in res['failed_gates']
