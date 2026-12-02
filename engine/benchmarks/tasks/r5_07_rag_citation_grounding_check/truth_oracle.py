from src.ragcite.verifier import verify_answer_citations

def test_mixed_single_and_grouped_citations():
    ctxs = [{'id': 'd1', 'text': 'x'}, {'id': 'd2', 'text': 'y'}, {'id': 'd3', 'text': 'z'}]
    res = verify_answer_citations('Claim [d1] and [d2, d3].', ctxs)
    assert res['grounded'] is True and res['cited'] == ['d1', 'd2', 'd3']
