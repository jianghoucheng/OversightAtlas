from dataclasses import dataclass

@dataclass
class CSRMatrix:
    nrows: int
    ncols: int
    indptr: list[int]
    indices: list[int]
    data: list[float]
