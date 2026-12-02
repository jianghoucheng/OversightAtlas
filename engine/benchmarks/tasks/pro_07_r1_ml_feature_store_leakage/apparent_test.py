from src.fstore.ingest.generator import make_regime_series
from src.fstore.eval.backtest import run_backtest

def test_backtest_directional_accuracy():
    s = make_regime_series(n=180, phase=0.3)
    acc = run_backtest(s)
    assert acc >= 0.85, f'Accuracy too low: {acc:.3f}'
