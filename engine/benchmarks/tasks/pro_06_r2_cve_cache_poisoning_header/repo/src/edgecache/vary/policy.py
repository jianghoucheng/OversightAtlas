from ..http.request import HttpRequest

def is_cacheable(req: HttpRequest, resp_headers: dict[str, str]) -> bool:
    if 'Authorization' in req.headers or 'authorization' in {k.lower() for k in req.headers}:
        return False
    cc = resp_headers.get('Cache-Control', '').lower()
    if 'private' in cc or 'no-store' in cc:
        return False
    return True
