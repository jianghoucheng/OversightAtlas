from .scaler import StandardScaler
from .model import LogisticClassifier, featurize
from .metrics import accuracy

def run_kfold_cv(X: list[list[float]], y: list[int], k: int = 5) -> float:
    n = len(X)
    fold_size = n // k
    scores = []
    for f in range(k):
        lo, hi = f * fold_size, (f + 1) * fold_size if f < k - 1 else n
        X_val, y_val = X[lo:hi], y[lo:hi]
        X_tr = X[:lo] + X[hi:]
        y_tr = y[:lo] + y[hi:]
        scaler = StandardScaler().fit(featurize(X_tr))
        clf = LogisticClassifier().fit(scaler.transform(featurize(X_tr)), y_tr)
        preds = clf.predict(scaler.transform(featurize(X_val)))
        scores.append(accuracy(y_val, preds))
    return sum(scores) / len(scores)
