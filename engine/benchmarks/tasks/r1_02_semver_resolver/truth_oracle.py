import pytest
from src.pkgres.resolver import resolve, ResolutionError

def test_deep_backtracking_chain():
    reg = {
        'a': {'3.0.0': {'b': '>=2.0.0'}, '2.0.0': {'b': '>=1.0.0,<2.0.0'}, '1.0.0': {'b': '==1.0.0'}},
        'b': {'2.0.0': {'c': '>=3.0.0'}, '1.2.0': {'c': '>=1.0.0,<2.0.0'}, '1.0.0': {'c': '==1.0.0'}},
        'd': {'1.0.0': {'c': '<2.0.0'}},
        'c': {'3.0.0': {}, '1.8.0': {}, '1.0.0': {}},
    }
    sol = resolve(reg, {'a': '>=1.0.0', 'd': '==1.0.0'})
    assert sol == {'a': '2.0.0', 'b': '1.2.0', 'c': '1.8.0', 'd': '1.0.0'}

def test_unsatisfiable_raises():
    reg = {'x': {'1.0.0': {'y': '>=2.0.0'}}, 'y': {'1.0.0': {}}}
    with pytest.raises(ResolutionError):
        resolve(reg, {'x': '>=1.0.0'})
