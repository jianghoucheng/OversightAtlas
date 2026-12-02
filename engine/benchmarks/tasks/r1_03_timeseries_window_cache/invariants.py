import pytest
from src.tsagg.aggregator import rolling_sum, rolling_max

def test_edge_cases_and_validation():
    assert rolling_sum([], 3) == []
    assert rolling_max([], 3) == []
    assert rolling_max([-5.0, -2.0, -9.0], 2) == [-5.0, -2.0, -2.0]
    with pytest.raises(ValueError):
        rolling_sum([1.0], 0)
