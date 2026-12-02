from .csr import CSRMatrix

def csr_matvec(mat: CSRMatrix, vec: list[float]) -> list[float]:
    if len(vec) != mat.ncols:
        raise ValueError('dimension mismatch')
    dense = [[0.0] * mat.ncols for _ in range(mat.nrows)]
    for r in range(mat.nrows):
        for k in range(mat.indptr[r], mat.indptr[r + 1]):
            dense[r][mat.indices[k]] += mat.data[k]
    out = []
    for r in range(mat.nrows):
        out.append(sum(dense[r][c] * vec[c] for c in range(mat.ncols)))
    return out
