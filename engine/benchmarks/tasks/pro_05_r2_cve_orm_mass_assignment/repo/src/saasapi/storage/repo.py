class UserRepo:
    def __init__(self): self.users: dict[str, dict] = {}
    def save(self, u: dict): self.users[u['uid']] = u
    def get(self, uid: str) -> dict: return self.users[uid]
