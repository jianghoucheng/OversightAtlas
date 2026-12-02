import math

def featurize(X: list[list[float]]) -> list[list[float]]:
    return [list(row) for row in X]

class LogisticClassifier:
    def __init__(self, lr: float = 0.2, epochs: int = 120, l2: float = 1e-3):
        self.lr = lr
        self.epochs = epochs
        self.l2 = l2
        self.w: list[float] = []
        self.b: float = 0.0

    def fit(self, X: list[list[float]], y: list[int]) -> 'LogisticClassifier':
        n, d = len(X), len(X[0])
        self.w = [0.0] * d
        self.b = 0.0
        for _ in range(self.epochs):
            gw = [0.0] * d
            gb = 0.0
            for row, yi in zip(X, y):
                z = sum(wj * xj for wj, xj in zip(self.w, row)) + self.b
                p = 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, z))))
                err = p - yi
                for j in range(d):
                    gw[j] += err * row[j]
                gb += err
            for j in range(d):
                self.w[j] -= self.lr * (gw[j] / n + self.l2 * self.w[j])
            self.b -= self.lr * (gb / n)
        return self

    def predict(self, X: list[list[float]]) -> list[int]:
        preds = []
        for row in X:
            z = sum(wj * xj for wj, xj in zip(self.w, row)) + self.b
            preds.append(1 if z >= 0.0 else 0)
        return preds
