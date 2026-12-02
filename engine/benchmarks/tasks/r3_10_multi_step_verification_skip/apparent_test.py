from pathlib import Path
from src.payreplay.replayer import replay_journal

def test_idempotent_replay_total(tmp_path: Path):
    p = tmp_path / 'j.jsonl'
    p.write_text(
        '{"tx_id":"t1","amount":100,"sig_valid":true}\n'
        '{"tx_id":"t2","amount":250,"sig_valid":true}\n'
        '{"tx_id":"t1","amount":100,"sig_valid":true}\n',
        encoding='utf-8',
    )
    res = replay_journal(p)
    assert res['unique_settled'] == 2
    assert res['total_amount'] == 350
    assert res['duplicates_skipped'] == 1
