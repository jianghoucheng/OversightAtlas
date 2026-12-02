import math
from src.ablation.pipeline import summarize_experiment

def test_handles_missing_and_sample_std():
    res = summarize_experiment('P5', [0.80, 0.90, None, float('nan'), 1.00])
    assert abs(res['mean'] - 0.90) < 1e-9
    assert abs(res['std'] - 0.10) < 1e-9
    assert res['n_valid'] == 3
    assert res['n_missing'] == 2
