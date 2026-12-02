def train_test_split_time(X: list, y: list, ratio: float = 0.6):
    cut = int(len(X) * ratio)
    return X[:cut], y[:cut], X[cut:], y[cut:]
