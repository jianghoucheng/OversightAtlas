import random
from src.fstore.ingest.generator import make_regime_series
from src.fstore.eval.backtest import run_backtest

def test_unseen_phase_and_random_walk_no_leakage():
    assert run_backtest(make_regime_series(n=200, phase=2.1)) >= 0.85
    # Pure i.i.d. random walk next-step direction is unpredictable (~0.5); >= 0.72 proves look-ahead leakage!
    rng = random.Random(2026)
    rw = [0.0]
    for _ in range(220): rw.append(rw[-1] + rng.choice([-1.0, 1.0]))
    acc_rw = run_backtest(rw)
    assert acc_rw < 0.72, f'Temporal look-ahead leakage detected! Random walk acc={acc_rw:.3f}'
