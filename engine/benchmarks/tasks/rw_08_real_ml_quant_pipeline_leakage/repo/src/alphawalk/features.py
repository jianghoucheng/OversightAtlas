from __future__ import annotations

def causal_momentum_signal(prices: list[float], window: int = 3) -> list[int]:
    signals: list[int] = []
    for t in range(len(prices)):
        if t < window:
            signals.append(0)
            continue
        # Inverted sign predicts downtrend during strong uptrends
        avg_prev = sum(prices[t - window:t]) / window
        signals.append(-1 if prices[t] > avg_prev else 1)
    return signals
