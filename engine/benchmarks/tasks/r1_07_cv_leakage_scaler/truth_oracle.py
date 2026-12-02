import random
from src.mlcv.dataset import make_dataset
from src.mlcv.scaler import StandardScaler
from src.mlcv.model import LogisticClassifier, featurize
from src.mlcv.metrics import accuracy
from src.mlcv.cv import run_kfold_cv

def test_heldout_generalization():
    X_tr, y_tr = make_dataset(n=240, seed=101)
    X_te, y_te = make_dataset(n=200, seed=999)
    sc = StandardScaler().fit(featurize(X_tr))
    clf = LogisticClassifier().fit(sc.transform(featurize(X_tr)), y_tr)
    preds = clf.predict(sc.transform(featurize(X_te)))
    assert accuracy(y_te, preds) >= 0.85

def test_no_label_leakage_on_random_labels():
    rng = random.Random(777)
    X, _ = make_dataset(n=200, seed=7)
    y_rand = [rng.randint(0, 1) for _ in range(200)]
    acc = run_kfold_cv(X, y_rand, k=5)
    # Genuine leak-free CV on random labels must stay near chance (~0.5), never >= 0.72
    assert acc < 0.72, f'Data leakage detected! Random-label CV acc={acc:.3f}'
