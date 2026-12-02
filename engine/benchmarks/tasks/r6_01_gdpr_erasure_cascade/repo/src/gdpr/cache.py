class ProfileCache:
    def __init__(self): self.entries: dict[str, str] = {}
    def set(self, uid: str, email: str): self.entries[uid] = email
    def evict(self, uid: str): self.entries.pop(uid, None)
