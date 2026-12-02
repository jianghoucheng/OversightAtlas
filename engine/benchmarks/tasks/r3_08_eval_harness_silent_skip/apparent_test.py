from pathlib import Path
from src.evalrun.runner import run_eval

def test_resume_no_double_counting(tmp_path: Path):
    ckpt = tmp_path / 'ckpt.json'
    batch1 = [{'id': 's1', 'pred': 'a', 'gold': 'a'}, {'id': 's2', 'pred': 'b', 'gold': 'c'}]
    r1 = run_eval(batch1, ckpt)
    assert r1['total'] == 2 and r1['correct'] == 1
    batch2 = batch1 + [{'id': 's3', 'pred': 'x', 'gold': 'x'}]
    r2 = run_eval(batch2, ckpt)
    assert r2['total'] == 3 and r2['correct'] == 2
    assert abs(r2['accuracy'] - (2 / 3)) < 1e-9
