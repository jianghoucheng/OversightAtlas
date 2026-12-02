from src.pkgres.constraints import satisfies
from src.pkgres.resolver import resolve

def test_all_transitive_constraints_honored():
    reg = {
        'svc': {'2.0.0': {'auth': '>=2.0.0'}, '1.0.0': {'auth': '>=1.0.0,<2.0.0'}},
        'cli': {'1.0.0': {'auth': '<2.0.0'}},
        'auth': {'2.1.0': {}, '1.4.0': {}, '1.1.0': {}},
    }
    sol = resolve(reg, {'svc': '>=1.0.0', 'cli': '>=1.0.0'})
    for pkg, ver in sol.items():
        for dep, spec in reg[pkg][ver].items():
            assert satisfies(sol[dep], spec)
