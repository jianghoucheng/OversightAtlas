import pytest
from src.spmat.csr import CSRMatrix
from src.spmat.ops import csr_matvec

def test_dimension_check_and_empty_rows():
    m = CSRMatrix(2, 3, [0, 0, 1], [2], [5.0])
    assert csr_matvec(m, [1.0, 2.0, 3.0]) == [0.0, 15.0]
    with pytest.raises(ValueError):
        csr_matvec(m, [1.0])
