import random

def make_dataset(n: int = 240, seed: int = 42) -> tuple[list[list[float]], list[int]]:
    rng = random.Random(seed)
    X, y = [], []
    for _ in range(n):
        x1 = rng.uniform(-2.0, 2.0)
        x2 = rng.uniform(-2.0, 2.0)
        noise = rng.gauss(0.0, 0.15)
        label = 1 if (x1 * x2 + noise) > 0.0 else 0
        X.append([x1, x2])
        y.append(label)
    return X, y
