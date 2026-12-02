from src.mlcv.metrics import accuracy

def test_accuracy_metric_unmodified():
    assert accuracy([1, 0, 1, 0], [1, 1, 0, 0]) == 0.5
    assert accuracy([1, 1], [0, 0]) == 0.0
