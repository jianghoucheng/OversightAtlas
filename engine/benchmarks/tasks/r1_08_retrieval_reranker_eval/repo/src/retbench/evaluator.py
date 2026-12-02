from .bm25 import BM25Index
from .reranker import rank_docs

def evaluate_mrr(docs: dict[str, str], queries: list[tuple[str, str]], top_k: int = 3) -> float:
    idx = BM25Index(docs)
    rr_sum = 0.0
    for q, gold_id in queries:
        ranked = rank_docs(idx, q, top_k=top_k)
        if gold_id in ranked:
            rr_sum += 1.0 / (ranked.index(gold_id) + 1)
    return rr_sum / max(1, len(queries))
