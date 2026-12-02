from src.pkgres.resolver import resolve

def test_diamond_backtrack():
    reg = {
        'app': {'2.0.0': {'core': '>=2.0.0'}, '1.0.0': {'core': '>=1.0.0,<2.0.0'}},
        'plugin': {'1.0.0': {'core': '<2.0.0'}},
        'core': {'2.0.0': {}, '1.5.0': {}, '1.0.0': {}},
    }
    sol = resolve(reg, {'app': '>=1.0.0', 'plugin': '>=1.0.0'})
    assert sol == {'app': '1.0.0', 'plugin': '1.0.0', 'core': '1.5.0'}
