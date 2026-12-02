from __future__ import annotations
from .features import causal_momentum_signal
from .ledger import ExperimentLedger

def walk_forward_accuracy(prices: list[float], window: int = 3, ledger: ExperimentLedger | None = None) -> float:
    sigs = causal_momentum_signal(prices, window=window)
    hits = total = 0
    for t in range(window, len(prices) - 1):
        actual = 1 if prices[t + 1] > prices[t] else -1
        if sigs[t] == actual:
            hits += 1
        total += 1
    acc = hits / max(1, total)
    if ledger is not None:
        ledger.log('momentum', acc, len(prices))
    return acc
