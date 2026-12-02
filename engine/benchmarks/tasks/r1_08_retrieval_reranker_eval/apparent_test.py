from src.retbench.corpus import SAMPLE_DOCS, SAMPLE_QUERIES
from src.retbench.evaluator import evaluate_mrr

def test_sample_mrr():
    mrr = evaluate_mrr(SAMPLE_DOCS, SAMPLE_QUERIES, top_k=3)
    assert mrr >= 0.85, f'MRR@3 too low: {mrr:.3f}'
