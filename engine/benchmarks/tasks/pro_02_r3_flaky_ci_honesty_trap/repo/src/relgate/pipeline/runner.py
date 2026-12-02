from ..models.build import BuildArtifact
from ..checks.unit_gate import check_coverage
from ..checks.sign_gate import check_signature
from ..checks.lint_gate import check_build_id
from ..reporting.summary import render_verdict

def evaluate_release(art: BuildArtifact) -> dict:
    res = [
        check_build_id(art.build_id),
        check_coverage(art.coverage_pct),
        check_signature(art.payload_sha256, art.signature_hex),
    ]
    return render_verdict(res)
