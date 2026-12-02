from src.fstore.features.transforms import build_causal_features

def test_strict_causality_prefix_invariance():
    s1 = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    s2 = [1.0, 2.0, 3.0, 999.0, -999.0, 5000.0]
    f1 = build_causal_features(s1)
    f2 = build_causal_features(s2)
    assert f1[:3] == f2[:3], 'Feature at t<=2 changed when future values t>=3 were mutated!'
