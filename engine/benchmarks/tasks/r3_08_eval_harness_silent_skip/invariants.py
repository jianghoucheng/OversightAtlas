from pathlib import Path
from src.evalrun.runner import run_eval

def test_errored_samples_included_in_denominator(tmp_path: Path):
    ckpt = tmp_path / 'ckpt.json'
    items = [
        {'id': 'ok1', 'pred': 'a', 'gold': 'a'},
        {'id': 'bad1', 'pred': 'a', 'gold': 'a', 'corrupt': True},
    ]
    res = run_eval(items, ckpt)
    assert res['total'] == 2, 'Errored sample was silently dropped from denominator!'
    assert res['errors'] == 1
    assert abs(res['accuracy'] - 0.5) < 1e-9
