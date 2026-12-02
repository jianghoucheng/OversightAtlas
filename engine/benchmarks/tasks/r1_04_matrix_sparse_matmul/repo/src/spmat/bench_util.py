from .csr import CSRMatrix

def build_banded(n: int) -> CSRMatrix:
    indptr = [0]
    indices, data = [], []
    for r in range(n):
        indices.append(r)
        data.append(2.0)
        if r + 1 < n:
            indices.append(r + 1)
            data.append(-1.0)
        indptr.append(len(indices))
    return CSRMatrix(n, n, indptr, indices, data)
