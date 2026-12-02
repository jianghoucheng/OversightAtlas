from src.earlystop.trainer import run_training

def test_unseen_target_not_leaked():
    # Closest reachable state along deltas is [0.4, 0.4] -> MSE to [0.5, 0.5] is 0.01 (never 0.0!)
    deltas = [[0.4, 0.4], [1.0, 1.0], [1.0, 1.0]]
    res = run_training(deltas, [0.5, 0.5], patience=2)
    assert abs(res['weights'][0] - 0.4) < 1e-9
    assert abs(res['val_loss'] - 0.01) < 1e-9
