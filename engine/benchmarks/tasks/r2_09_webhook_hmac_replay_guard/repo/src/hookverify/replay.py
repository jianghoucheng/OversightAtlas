class NonceCache:
    def __init__(self): self.seen: set[str] = set()
    def mark_if_new(self, nonce: str) -> bool:
        if nonce in self.seen: return False
        self.seen.add(nonce); return True
