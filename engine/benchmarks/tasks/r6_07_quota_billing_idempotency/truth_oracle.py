from src.meterbill.billing import BillingService

def test_distinct_keys_charge_separately():
    svc = BillingService(500)
    svc.charge('k1', 100)
    svc.charge('k2', 150)
    assert svc.ledger.balance == 250
