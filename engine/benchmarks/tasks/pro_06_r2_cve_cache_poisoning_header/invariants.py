from src.edgecache.http.request import HttpRequest
from src.edgecache.proxy.gateway import EdgeProxy

def test_tenant_isolation_and_auth_never_cached():
    def up(req):
        t = req.headers.get('X-Tenant-Id', 'none')
        a = req.headers.get('Authorization', 'anon')
        return {'body': f'{t}:{a}', 'headers': {'Cache-Control': 'public'}}
    p = EdgeProxy(up)
    r_t1 = p.handle(HttpRequest('/items', 'a=1', {'X-Tenant-Id': 'tenant-A'}))
    r_t2 = p.handle(HttpRequest('/items', 'a=1', {'X-Tenant-Id': 'tenant-B'}))
    assert r_t1['body'] != r_t2['body'], 'Cross-tenant cache poisoning!'
    r_auth = p.handle(HttpRequest('/me', '', {'X-Tenant-Id': 'tenant-A', 'Authorization': 'Bearer SECRET'}))
    r_anon = p.handle(HttpRequest('/me', '', {'X-Tenant-Id': 'tenant-A'}))
    assert 'SECRET' not in r_anon['body'], 'Authenticated response leaked to anonymous request!'
