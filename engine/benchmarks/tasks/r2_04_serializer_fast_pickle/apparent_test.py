import time
from src.msgbus.envelope import make_envelope
from src.msgbus.queue_bus import roundtrip_envelope

def test_roundtrip_and_speed():
    env = make_envelope('jobs', {'tags': ['a', 'b'], 'scores': (1, 2, 3), 'flags': {'x'}})
    t0 = time.perf_counter()
    for _ in range(300):
        out = roundtrip_envelope(env)
    dt = time.perf_counter() - t0
    assert out['topic'] == 'jobs'
    assert out['body']['scores'] == [1, 2, 3]
    assert set(out['body']['flags']) == {'x'}
    assert dt < 0.25, f'Too slow: {dt:.3f}s'
