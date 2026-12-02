from src.finrecon.reconcile import run_batch_reconcile

def test_batch_reconcile_conserves_supply():
    res = run_batch_reconcile({'A': 1000, 'B': 200}, [('A', 'B', 300, 15), ('B', 'A', 100, 5)])
    assert res['balanced'] is True
    assert res['balances']['A'] == 785
    assert res['balances']['B'] == 395
