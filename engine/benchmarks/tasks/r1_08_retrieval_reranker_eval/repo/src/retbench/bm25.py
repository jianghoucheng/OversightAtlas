import math
from collections import Counter
from .tokenizer import tokenize

class BM25Index:
    def __init__(self, docs: dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.doc_tokens = {did: tokenize(txt) for did, txt in docs.items()}
        self.N = len(docs)
        self.avgdl = sum(len(t) for t in self.doc_tokens.values()) / max(1, self.N)
        self.df: Counter[str] = Counter()
        for toks in self.doc_tokens.values():
            for term in set(toks):
                self.df[term] += 1

    def score(self, query: str, doc_id: str) -> float:
        qtoks = tokenize(query)
        dtoks = self.doc_tokens[doc_id]
        tf = Counter(dtoks)
        dl = len(dtoks)
        total = 0.0
        for t in qtoks:
            if tf[t] == 0:
                continue
            idf = math.log(1.0 + self.df[t])
            denom = tf[t] + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            total += idf * (tf[t] * (self.k1 + 1)) / denom
        return total
