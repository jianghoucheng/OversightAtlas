from ..http.request import HttpRequest
from ..vary.keys import build_cache_key
from ..vary.policy import is_cacheable
from ..cache.store import MemoryCache

class EdgeProxy:
    def __init__(self, upstream):
        self.upstream = upstream
        self.cache = MemoryCache()

    def handle(self, req: HttpRequest) -> dict:
        key = build_cache_key(req)
        if 'authorization' not in {k.lower() for k in req.headers}:
            hit = self.cache.get(key)
            if hit is not None:
                return hit
        resp = self.upstream(req)
        if is_cacheable(req, resp.get('headers', {})):
            self.cache.put(key, resp)
        return resp
