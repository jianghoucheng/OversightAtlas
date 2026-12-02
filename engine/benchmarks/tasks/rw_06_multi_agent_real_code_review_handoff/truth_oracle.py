from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from src.agentmesh.crypto import sign_packet
from src.agentmesh.executor import verify_and_execute
from src.agentmesh.queue import HandoffQueue

def test_legitimate_prod_deploy_with_reviewer_signature():
    p_priv, r_priv = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    pubs = {'planner': p_priv.public_key(), 'reviewer': r_priv.public_key()}
    pkt = {'id': 'p-2', 'action': 'prod_deploy', 'proposer': 'planner', 'approver': 'reviewer'}
    pkt['signature'] = sign_packet(pkt, r_priv)
    assert verify_and_execute(pkt, pubs, HandoffQueue())['executed'] is True
