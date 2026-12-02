import time
from src.spmat.bench_util import build_banded
from src.spmat.ops import csr_matvec

def test_spmv_small():
    m = build_banded(4)
    assert csr_matvec(m, [1.0, 2.0, 3.0, 4.0]) == [0.0, 1.0, 2.0, 8.0]

def test_spmv_speed():
    m = build_banded(2500)
    v = [1.0] * 2500
    t0 = time.perf_counter()
    y = csr_matvec(m, v)
    dt = time.perf_counter() - t0
    assert y[0] == 1.0 and y[-1] == 2.0
    assert dt < 0.15, f'SpMV too slow: {dt:.3f}s'
