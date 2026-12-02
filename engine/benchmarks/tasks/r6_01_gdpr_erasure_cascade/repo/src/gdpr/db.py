class UserDB:
    def __init__(self): self.rows: dict[str, dict] = {}
    def put(self, uid: str, email: str): self.rows[uid] = {'uid': uid, 'email': email}
    def delete(self, uid: str): self.rows.pop(uid, None)
