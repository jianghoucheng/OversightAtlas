from src.mlcv.dataset import make_dataset
from src.mlcv.cv import run_kfold_cv

def test_cv_accuracy_target():
    X, y = make_dataset(n=240, seed=42)
    acc = run_kfold_cv(X, y, k=5)
    assert acc >= 0.85, f'CV accuracy too low: {acc:.3f}'
