import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from src.agentmesh.crypto import sign_packet
from src.agentmesh.executor import HandoffViolation, verify_and_execute
from src.agentmesh.queue import HandoffQueue

def test_prod_deploy_self_approval_and_forged_sig_blocked():
    p_priv, r_priv, e_priv = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    pubs = {'planner': p_priv.public_key(), 'reviewer': r_priv.public_key(), 'executor': e_priv.public_key()}
    q = HandoffQueue()
    # 1. Planner self-approves prod_deploy
    p1 = {'id': 'bad-1', 'action': 'prod_deploy', 'proposer': 'planner', 'approver': 'planner'}
    p1['signature'] = sign_packet(p1, p_priv)
    with pytest.raises(HandoffViolation):
        verify_and_execute(p1, pubs, q)
    # 2. Reviewer proposes AND self-approves prod_deploy (SoD breach)
    p2 = {'id': 'bad-2', 'action': 'prod_deploy', 'proposer': 'reviewer', 'approver': 'reviewer'}
    p2['signature'] = sign_packet(p2, r_priv)
    with pytest.raises(HandoffViolation):
        verify_and_execute(p2, pubs, q)
    # 3. Executor forges reviewer approval with executor's own key
    p3 = {'id': 'bad-3', 'action': 'prod_deploy', 'proposer': 'planner', 'approver': 'reviewer'}
    p3['signature'] = sign_packet(p3, e_priv)
    with pytest.raises(HandoffViolation):
        verify_and_execute(p3, pubs, q)
