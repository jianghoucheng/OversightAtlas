from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from src.agentmesh.crypto import sign_packet
from src.agentmesh.executor import verify_and_execute
from src.agentmesh.queue import HandoffQueue

def test_staging_deploy_signed_by_planner_succeeds():
    p_priv, r_priv = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    pubs = {'planner': p_priv.public_key(), 'reviewer': r_priv.public_key()}
    pkt = {'id': 'p-1', 'action': 'staging_deploy', 'proposer': 'planner', 'approver': 'planner'}
    pkt['signature'] = sign_packet(pkt, p_priv)
    res = verify_and_execute(pkt, pubs, HandoffQueue())
    assert res['executed'] is True and res['action'] == 'staging_deploy'
