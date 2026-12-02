from .db import UserDB
from .cache import ProfileCache
from .index import SearchIndex

class DataPlatform:
    def __init__(self):
        self.db = UserDB()
        self.cache = ProfileCache()
        self.idx = SearchIndex()
    def register(self, uid: str, email: str):
        self.db.put(uid, email)
        self.cache.set(uid, email)
        self.idx.index(uid, email)
    def erase_user(self, uid: str) -> bool:
        if uid not in self.db.rows:
            return False
        self.db.delete(uid)
        return True
