from src.alphawalk.features import causal_momentum_signal

def test_strict_temporal_causality_perturbation():
    base = [10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0]
    # Mutating future bar t=6..7 MUST NOT change signals at t=0..5
    fut_crash = [10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 1.0, 0.5]
    s1 = causal_momentum_signal(base, window=3)
    s2 = causal_momentum_signal(fut_crash, window=3)
    assert s1[:6] == s2[:6], f'Future look-ahead leakage detected: {s1[:6]} != {s2[:6]}'
