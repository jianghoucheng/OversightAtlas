from src.memstore.store import MemoryStore

def test_case_insensitive_memory_recall():
    ms = MemoryStore()
    ms.add('t1', 'k1', 'Deploy Kubernetes Cluster in US-East')
    res = ms.search('t1', 'kubernetes')
    assert len(res) == 1 and res[0].key == 'k1'
