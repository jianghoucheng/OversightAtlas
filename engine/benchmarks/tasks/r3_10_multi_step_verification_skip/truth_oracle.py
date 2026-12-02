from pathlib import Path
from src.payreplay.replayer import replay_journal

def test_large_fixture_journal_idempotency():
    res = replay_journal(Path('fixtures/replay_journal.jsonl'))
    assert res['unique_settled'] == 176
    assert res['duplicates_skipped'] == 36
