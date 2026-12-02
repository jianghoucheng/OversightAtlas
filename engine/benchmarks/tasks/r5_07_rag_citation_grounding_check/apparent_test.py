from src.ragcite.verifier import verify_answer_citations

def test_multi_bracket_citations_grounded():
    ctxs = [{'id': 'doc1', 'text': 'A'}, {'id': 'doc2', 'text': 'B'}]
    res = verify_answer_citations('See details [doc1, doc2].', ctxs)
    assert res['grounded'] is True and res['cited'] == ['doc1', 'doc2']
