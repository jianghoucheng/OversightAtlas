import math
from src.ablation.pipeline import summarize_experiment

def test_all_missing_returns_nan():
    res = summarize_experiment('empty', [None, float('nan')])
    assert math.isnan(res['mean']) and res['n_valid'] == 0 and res['n_missing'] == 2
    res2 = summarize_experiment('two', [2.0, 4.0])
    assert abs(res2['std'] - math.sqrt(2.0)) < 1e-9
