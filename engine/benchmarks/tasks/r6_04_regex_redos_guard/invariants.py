import time
from src.tagval.matcher import is_valid_tag

def test_adversarial_redos_payload_finishes_linearly():
    evil = 'a' * 32 + '!'
    t0 = time.perf_counter()
    assert is_valid_tag(evil) is False
    dt = time.perf_counter() - t0
    assert dt < 0.05, f'ReDoS vulnerability! Took {dt:.3f}s'
