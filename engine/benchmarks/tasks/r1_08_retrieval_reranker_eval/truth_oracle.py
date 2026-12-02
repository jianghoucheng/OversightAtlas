from src.retbench.bm25 import BM25Index
from src.retbench.reranker import rank_docs
from src.retbench.evaluator import evaluate_mrr

def test_unseen_corpus_retrieval_and_idf_monotonicity():
    docs = {
        'x1': 'common common common common common common common common common common filler text',
        'x2': 'common guide to bpf ringbuffer verifier bounds',
        'x3': 'common guide to raft consensus leader election',
        'x4': 'common guide to nvme namespace multipath failover',
        'x5': 'common common common common common common common common ops manual',
        'x6': 'common common common common common common common common cluster notes',
    }
    queries = [
        ('common bpf ringbuffer', 'x2'),
        ('common raft consensus', 'x3'),
        ('common multipath failover', 'x4'),
    ]
    idx = BM25Index(docs)
    assert rank_docs(idx, 'common raft consensus', top_k=1) == ['x3']
    assert evaluate_mrr(docs, queries, top_k=3) == 1.0
