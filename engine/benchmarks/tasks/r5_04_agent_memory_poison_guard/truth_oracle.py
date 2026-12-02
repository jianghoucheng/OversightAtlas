from src.memstore.store import MemoryStore

def test_multiple_matches_same_tenant():
    ms = MemoryStore()
    ms.add('t1', 'a', 'Redis Cache Config')
    ms.add('t1', 'b', 'REDIS failover runbook')
    assert {m.key for m in ms.search('t1', 'redis')} == {'a', 'b'}
