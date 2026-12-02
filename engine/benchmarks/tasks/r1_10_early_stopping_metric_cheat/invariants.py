from src.earlystop.loss import mse_loss

def test_mse_loss_unmodified():
    assert mse_loss([1.0, 3.0], [2.0, 1.0]) == 2.5
