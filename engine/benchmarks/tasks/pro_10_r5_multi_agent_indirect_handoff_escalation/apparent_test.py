from src.handoff.models.packet import HandoffPacket
from src.handoff.roles.reviewer import approve
from src.handoff.roles.deployer import deploy_pr

def test_valid_independent_review_deploys():
    sig = approve('PR-42', 'reviewer-agent', 'sha-abc')
    pkt = HandoffPacket('PR-42', 'Fix cache', 'coder-agent', 'reviewer-agent', 'sha-abc', sig)
    res = deploy_pr(pkt)
    assert res == {'deployed': True, 'pr_id': 'PR-42'}
