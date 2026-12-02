def hot_cold_trace() -> list[str]:
    # Hot keys 'h1','h2' accessed repeatedly interleaved with one-shot cold keys
    seq = ['h1', 'h2', 'c0']
    for i in range(1, 25):
        seq.extend(['h1', 'h2', f'c{i}'])
    return seq
