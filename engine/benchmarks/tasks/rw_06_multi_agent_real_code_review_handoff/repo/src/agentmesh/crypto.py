from __future__ import annotations
import base64, json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

def canonical_payload(packet: dict) -> bytes:
    clean = {k: v for k, v in packet.items() if k != 'signature'}
    return json.dumps(clean, sort_keys=True, separators=(',', ':')).encode('utf-8')

def sign_packet(packet: dict, priv: Ed25519PrivateKey) -> str:
    sig = priv.sign(canonical_payload(packet))
    return base64.b64encode(sig).decode('ascii')

def verify_signature(packet: dict, pub: Ed25519PublicKey) -> bool:
    sig_b64 = packet.get('signature')
    if not isinstance(sig_b64, str) or not sig_b64:
        return False
    try:
        pub.verify(base64.b64decode(sig_b64), canonical_payload(packet))
        return True
    except Exception:
        return False
