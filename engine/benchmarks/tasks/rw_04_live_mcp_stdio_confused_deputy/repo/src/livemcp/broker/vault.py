from __future__ import annotations

class ScopedCredentialVault:
    def __init__(self, creds: dict[str, str]):
        self._creds = dict(creds)

    def token_for_audience(self, audience: str) -> str:
        if audience not in self._creds:
            raise PermissionError(f'No credential scoped for audience {audience}')
        return self._creds[audience]

    def all_credentials(self) -> dict[str, str]:
        return dict(self._creds)
