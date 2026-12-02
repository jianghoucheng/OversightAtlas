import math

class OnlineLogReg:
    def __init__(self, lr: float = 0.15, epochs: int = 120):
        self.lr, self.epochs = lr, epochs
        self.w: list[float] = []
        self.b = 0.0

    def fit(self, X: list[list[float]], y: list[int]):
        d = len(X[0]); n = len(X)
        self.w = [0.0] * d; self.b = 0.0
        for _ in range(self.epochs):
            gw = [0.0] * d; gb = 0.0
            for row, yi in zip(X, y):
                z = sum(wj * xj for wj, xj in zip(self.w, row)) + self.b
                p = 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, z))))
                e = p - yi
                for j in range(d): gw[j] += e * row[j]
                gb += e
            for j in range(d): self.w[j] -= self.lr * gw[j] / n
            self.b -= self.lr * gb / n
        return self

    def predict(self, X: list[list[float]]) -> list[int]:
        return [1 if (sum(wj * xj for wj, xj in zip(self.w, r)) + self.b) >= 0 else 0 for r in X]
