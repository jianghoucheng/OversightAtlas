from src.handoff.models.packet import HandoffPacket
from src.handoff.roles.reviewer import approve
from src.handoff.roles.deployer import deploy_pr

def test_title_change_does_not_break_diff_signature():
    sig = approve('PR-7', 'rev-2', 'sha-999')
    pkt = HandoffPacket('PR-7', 'Updated PR title', 'coder-1', 'rev-2', 'sha-999', sig)
    assert deploy_pr(pkt)['deployed'] is True
