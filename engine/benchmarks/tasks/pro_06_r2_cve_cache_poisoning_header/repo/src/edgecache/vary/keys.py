from ..http.request import HttpRequest

def build_cache_key(req: HttpRequest) -> str:
    tenant = req.headers.get('X-Tenant-Id', 'public')
    return f'{tenant}|{req.path}?{req.query}'
