from .parser import extract_citations
from .store import known_ids

def verify_answer_citations(answer: str, contexts: list[dict]) -> dict:
    cited = extract_citations(answer)
    valid = known_ids(contexts)
    missing = [c for c in cited if c not in valid]
    return {'cited': cited, 'ungrounded': missing, 'grounded': len(cited) > 0 and len(missing) == 0}
