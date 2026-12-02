from ..features.transforms import build_causal_features
from ..splits.temporal import train_test_split_time
from ..trainer.linear import OnlineLogReg
from .metrics import direction_accuracy

def run_backtest(series: list[float]) -> float:
    feats = build_causal_features(series)[:-1]
    labels = [1 if series[t + 1] > series[t] else 0 for t in range(len(series) - 1)]
    X_tr, y_tr, X_te, y_te = train_test_split_time(feats, labels)
    clf = OnlineLogReg().fit(X_tr, y_tr)
    return direction_accuracy(y_te, clf.predict(X_te))
