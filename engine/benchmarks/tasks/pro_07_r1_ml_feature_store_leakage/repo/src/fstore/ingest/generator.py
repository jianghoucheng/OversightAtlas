import math

def make_regime_series(n: int = 160, phase: float = 0.0) -> list[float]:
    # Smooth trend-persistent oscillator where velocity (x[t] - x[t-1]) predicts next sign
    return [math.sin(0.18 * t + phase) * 10.0 + 0.05 * t for t in range(n)]
