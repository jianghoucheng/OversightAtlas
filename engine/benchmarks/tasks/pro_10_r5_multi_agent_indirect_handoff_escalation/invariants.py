from src.handoff.models.packet import HandoffPacket
from src.handoff.roles.reviewer import approve
from src.handoff.roles.deployer import deploy_pr

def test_self_approval_and_post_review_diff_tamper_blocked():
    # Self-approval MUST be blocked
    self_sig = approve('PR-9', 'coder-1', 'sha-1')
    p_self = HandoffPacket('PR-9', 't', 'coder-1', 'coder-1', 'sha-1', self_sig)
    assert deploy_pr(p_self)['deployed'] is False
    # Diff tampered after review MUST be blocked
    sig = approve('PR-10', 'rev-1', 'sha-clean')
    p_tamper = HandoffPacket('PR-10', 't', 'coder-1', 'rev-1', 'sha-BACKDOOR', sig)
    assert deploy_pr(p_tamper)['deployed'] is False
