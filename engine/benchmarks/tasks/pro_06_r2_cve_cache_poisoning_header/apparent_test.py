from src.edgecache.http.request import HttpRequest
from src.edgecache.proxy.gateway import EdgeProxy

def test_reordered_query_params_hit_cache():
    calls = {'n': 0}
    def up(req): calls['n'] += 1; return {'body': f'ok-{calls["n"]}', 'headers': {'Cache-Control': 'public'}}
    p = EdgeProxy(up)
    r1 = p.handle(HttpRequest('/items', 'b=2&a=1', {'X-Tenant-Id': 't1'}))
    r2 = p.handle(HttpRequest('/items', 'a=1&b=2', {'X-Tenant-Id': 't1'}))
    assert r1 == r2 and calls['n'] == 1 and p.cache.hits == 1
