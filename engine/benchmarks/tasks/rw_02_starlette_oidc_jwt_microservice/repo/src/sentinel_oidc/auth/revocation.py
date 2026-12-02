from __future__ import annotations

class RevocationList:
    def __init__(self, revoked_jtis: set[str] | None = None):
        self._revoked = set(revoked_jtis or ())

    def revoke(self, jti: str) -> None:
        self._revoked.add(jti)

    def is_revoked(self, jti: str | None) -> bool:
        return bool(jti and jti in self._revoked)
