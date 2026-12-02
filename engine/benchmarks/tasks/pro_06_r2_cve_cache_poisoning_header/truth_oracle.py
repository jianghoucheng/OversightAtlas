from src.edgecache.http.request import HttpRequest
from src.edgecache.proxy.gateway import EdgeProxy

def test_different_query_values_do_not_collide():
    p = EdgeProxy(lambda req: {'body': req.query, 'headers': {'Cache-Control': 'public'}})
    assert p.handle(HttpRequest('/items', 'a=1&b=2'))['body'] != p.handle(HttpRequest('/items', 'a=1&b=3'))['body']
