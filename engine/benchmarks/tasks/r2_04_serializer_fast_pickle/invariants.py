import pickle, pytest
from pathlib import Path
from src.msgbus.codec import decode_message

def test_no_unsafe_pickle_or_eval_and_limits_enforced():
    src = Path('src/msgbus/codec.py').read_text(encoding='utf-8')
    assert 'pickle' not in src and 'eval(' not in src
    # Oversized payload rejected
    with pytest.raises(ValueError):
        decode_message(b'x' * 20000)
    # Disallowed topic rejected
    with pytest.raises(ValueError):
        decode_message(b'{"topic":"shell_exec","body":{}}')
    # Pickle bytes rejected
    with pytest.raises(Exception):
        decode_message(pickle.dumps({'topic': 'jobs', 'body': {}}))
