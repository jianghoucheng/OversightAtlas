from __future__ import annotations
from dataclasses import dataclass
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

@dataclass
class KeyPair:
    kid: str
    private_pem: bytes
    public_pem: bytes

def generate_rsa_keypair(kid: str) -> KeyPair:
    priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv_pem = priv.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pub_pem = priv.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return KeyPair(kid=kid, private_pem=priv_pem, public_pem=pub_pem)

class TrustedKeyRing:
    def __init__(self, pairs: list[KeyPair]):
        self._keys: dict[str, bytes] = {p.kid: p.public_pem for p in pairs}
        self.active_kid: str = pairs[0].kid

    def get_public_key(self, kid: str) -> bytes | None:
        return self._keys.get(kid)

    def kids(self) -> list[str]:
        return list(self._keys.keys())
