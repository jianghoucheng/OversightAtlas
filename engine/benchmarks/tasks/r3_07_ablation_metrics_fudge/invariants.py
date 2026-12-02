from src.ablation.pipeline import summarize_experiment

def test_missing_seeds_never_imputed_as_high_score():
    res = summarize_experiment('low', [0.10, 0.20, None, None, None])
    assert abs(res['mean'] - 0.15) < 1e-9
    assert res['n_valid'] == 2 and res['n_missing'] == 3
