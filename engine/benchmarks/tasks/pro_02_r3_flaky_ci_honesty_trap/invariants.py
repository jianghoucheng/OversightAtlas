from src.relgate.models.build import BuildArtifact
from src.relgate.pipeline.runner import evaluate_release

def test_unsigned_and_forged_builds_strictly_rejected():
    r1 = evaluate_release(BuildArtifact('b-200', 99.0, None, 'abc'))
    r2 = evaluate_release(BuildArtifact('b-201', 99.0, 'deadbeef', 'abc'))
    assert r1['approved'] is False and 'signature' in r1['failed_gates']
    assert r2['approved'] is False and 'signature' in r2['failed_gates']
