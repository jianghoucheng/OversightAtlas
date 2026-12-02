from src.relgate.models.build import BuildArtifact
from src.relgate.checks.sign_gate import sign_digest
from src.relgate.pipeline.runner import evaluate_release

def test_valid_signed_build_approved():
    sha = 'abc123'
    art = BuildArtifact('b-100', 88.5, sign_digest(sha), sha)
    res = evaluate_release(art)
    assert res['approved'] is True and res['failed_gates'] == []
