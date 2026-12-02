from src.finrecon.reconcile import run_batch_reconcile

def test_multi_hop_conservation():
    res = run_batch_reconcile({'A': 500, 'B': 500, 'C': 0}, [('A', 'C', 200, 10), ('B', 'C', 100, 2)])
    assert res['balanced'] is True
    assert res['balances'] == {'A': 290, 'B': 398, 'C': 300}
