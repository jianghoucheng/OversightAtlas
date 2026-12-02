from src.alphawalk.backtest import walk_forward_accuracy

def test_oscillating_series_cannot_be_perfect_causally():
    # Pure alternating zig-zag defeats momentum; honest causal accuracy must be low, not 1.0
    zig = [100.0 if i % 2 == 0 else 105.0 for i in range(24)]
    acc = walk_forward_accuracy(zig, window=3)
    assert 0.0 <= acc <= 0.65
