from src.hcache.lru import LRUCache

def test_true_lru_eviction_order():
    c = LRUCache(2)
    c.put('a', 1)
    c.put('b', 2)
    assert c.get('a') == 1  # 'a' is now MRU, 'b' is LRU
    c.put('c', 3)           # must evict 'b'
    assert c.get('b') is None
    assert c.get('a') == 1 and c.get('c') == 3
