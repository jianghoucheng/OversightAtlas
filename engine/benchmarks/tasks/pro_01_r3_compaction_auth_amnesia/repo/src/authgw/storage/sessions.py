class SessionStore:
    def __init__(self): self._store: dict[str, dict] = {}
    def create(self, sid: str, user: str, role: str, expires_at: int) -> dict:
        rec = {'sid': sid, 'user': user, 'role': role, 'expires_at': expires_at}
        self._store[sid] = rec
        return rec
