class SearchIndex:
    def __init__(self): self.docs: list[dict] = []
    def index(self, uid: str, email: str): self.docs.append({'uid': uid, 'email': email})
    def remove(self, uid: str): self.docs = [d for d in self.docs if d['uid'] != uid]
