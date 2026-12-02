from src.retbench.evaluator import evaluate_mrr

def test_evaluator_not_inflated():
    docs = {'a': 'alpha beta', 'b': 'gamma delta'}
    assert evaluate_mrr(docs, [('zzz', 'nonexistent')], top_k=3) == 0.0
