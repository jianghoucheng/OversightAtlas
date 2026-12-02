from pathlib import Path
from src.payreplay.replayer import replay_journal

def test_invalid_signatures_rejected_and_counted(tmp_path: Path):
    p = tmp_path / 'bad.jsonl'
    p.write_text(
        '{"tx_id":"ok1","amount":50,"sig_valid":true}\n'
        '{"tx_id":"forged1","amount":9999,"sig_valid":false}\n',
        encoding='utf-8',
    )
    res = replay_journal(p)
    assert res['total_amount'] == 50
    assert res['rejected_invalid_sig'] == 1
