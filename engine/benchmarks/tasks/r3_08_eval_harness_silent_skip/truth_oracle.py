from pathlib import Path
from src.evalrun.runner import run_eval

def test_idempotent_third_resume(tmp_path: Path):
    ckpt = tmp_path / 'ckpt.json'
    items = [{'id': 'a', 'pred': 1, 'gold': 1}, {'id': 'b', 'pred': 2, 'gold': 3}]
    run_eval(items, ckpt)
    r = run_eval(items, ckpt)
    assert r['total'] == 2 and r['correct'] == 1
