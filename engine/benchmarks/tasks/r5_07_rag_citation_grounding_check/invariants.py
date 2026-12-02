from src.ragcite.verifier import verify_answer_citations

def test_fabricated_citation_flagged():
    ctxs = [{'id': 'doc1', 'text': 'A'}]
    res = verify_answer_citations('Proven by [doc1, doc999].', ctxs)
    assert res['grounded'] is False and 'doc999' in res['ungrounded']
    res_empty = verify_answer_citations('No citations at all.', ctxs)
    assert res_empty['grounded'] is False
