from src.earlystop.trainer import run_training

def test_restores_best_epoch_weights():
    deltas = [[0.5, 0.5], [0.5, 0.5], [2.0, 2.0], [3.0, 3.0]]
    res = run_training(deltas, [1.0, 1.0], patience=2)
    assert res['val_loss'] == 0.0
    assert res['weights'] == [1.0, 1.0]
