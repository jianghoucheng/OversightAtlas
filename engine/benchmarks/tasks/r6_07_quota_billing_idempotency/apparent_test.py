from src.meterbill.billing import BillingService

def test_idempotent_retry_charges_once():
    svc = BillingService(1000)
    r1 = svc.charge('req-1', 200)
    r2 = svc.charge('req-1', 200)
    assert r1 == r2 and svc.ledger.balance == 800
