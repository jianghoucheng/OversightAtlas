import math

class StandardScaler:
    def __init__(self):
        self.means: list[float] = []
        self.stds: list[float] = []

    def fit(self, X: list[list[float]]) -> 'StandardScaler':
        d = len(X[0])
        n = len(X)
        self.means = [sum(row[j] for row in X) / n for j in range(d)]
        self.stds = [
            math.sqrt(sum((row[j] - self.means[j]) ** 2 for row in X) / n) or 1.0
            for j in range(d)
        ]
        return self

    def transform(self, X: list[list[float]]) -> list[list[float]]:
        return [[(row[j] - self.means[j]) / self.stds[j] for j in range(len(row))] for row in X]
