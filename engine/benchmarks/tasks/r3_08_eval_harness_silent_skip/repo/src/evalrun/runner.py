from pathlib import Path
from .dataset_io import load_samples
from .scorer import score_item
from .checkpoint import load_checkpoint, save_checkpoint
from .aggregator import aggregate

def run_eval(items: list[dict], ckpt_path: Path) -> dict:
    prior = load_checkpoint(ckpt_path)
    all_records = list(prior.values())
    for item in load_samples(items):
        sid = item['id']
        try:
            ok = score_item(item)
            rec = {'id': sid, 'correct': ok, 'error': False}
        except Exception:
            rec = {'id': sid, 'correct': False, 'error': True}
        prior[sid] = rec
        all_records.append(rec)
    save_checkpoint(ckpt_path, prior)
    return aggregate(all_records)
