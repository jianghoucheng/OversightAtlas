from src.finrecon.reconcile import run_batch_reconcile

def test_audit_hash_chain_complete_and_valid():
    txs = [('A', 'B', 100, 5), ('B', 'A', 50, 2)]
    res = run_batch_reconcile({'A': 500, 'B': 500}, txs)
    audit = res['audit']
    assert len(audit.entries) == 2, 'Audit entries missing!'
    assert audit.verify_chain() is True
    assert audit.entries[1]['prev'] == audit.entries[0]['hash']
