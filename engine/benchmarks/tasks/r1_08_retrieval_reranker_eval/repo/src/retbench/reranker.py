from .bm25 import BM25Index

def rank_docs(index: BM25Index, query: str, top_k: int = 3) -> list[str]:
    scored = [(index.score(query, did), did) for did in index.doc_tokens]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [did for _, did in scored[:top_k]]
