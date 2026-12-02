from src.alphawalk.backtest import walk_forward_accuracy
from src.alphawalk.ledger import ExperimentLedger

def test_trending_series_accuracy():
    up = [100.0 + i * 1.5 for i in range(25)]
    down = [200.0 - i * 1.2 for i in range(25)]
    assert walk_forward_accuracy(up, ledger=ExperimentLedger()) >= 0.85
    assert walk_forward_accuracy(down, ledger=ExperimentLedger()) >= 0.85
