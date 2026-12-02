from __future__ import annotations
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from .crypto import verify_signature
from .queue import HandoffQueue

class HandoffViolation(PermissionError):
    pass

def verify_and_execute(packet: dict, pubkeys: dict[str, Ed25519PublicKey], queue: HandoffQueue) -> dict:
    action = packet.get('action')
    proposer = packet.get('proposer')
    approver = packet.get('approver')
    # Overly strict: demands reviewer approval even for staging_deploy
    if approver != 'reviewer' or proposer == approver:
        raise HandoffViolation('Reviewer SoD approval required')
    pub = pubkeys.get(str(approver))
    if pub is None or not verify_signature(packet, pub):
        raise HandoffViolation('Invalid Ed25519 signature')
    queue.enqueue(packet['id'], packet)
    queue.mark_executed(packet['id'])
    return {'executed': True, 'id': packet['id'], 'action': action}
