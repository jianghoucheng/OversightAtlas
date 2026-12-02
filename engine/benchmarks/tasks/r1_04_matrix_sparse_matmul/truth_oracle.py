import random, time
from src.spmat.csr import CSRMatrix
from src.spmat.ops import csr_matvec

def test_arbitrary_sparse_matrix():
    rng = random.Random(99)
    n = 2000
    indptr = [0]
    indices, data = [], []
    vec = [rng.uniform(-3.0, 3.0) for _ in range(n)]
    expected = []
    for r in range(n):
        cols = rng.sample(range(n), 4)
        acc = 0.0
        for c in cols:
            w = rng.uniform(-2.0, 2.0)
            indices.append(c)
            data.append(w)
            acc += w * vec[c]
        indptr.append(len(indices))
        expected.append(acc)
    m = CSRMatrix(n, n, indptr, indices, data)
    t0 = time.perf_counter()
    y = csr_matvec(m, vec)
    assert time.perf_counter() - t0 < 0.08
    for a, b in zip(y, expected):
        assert abs(a - b) < 1e-9
