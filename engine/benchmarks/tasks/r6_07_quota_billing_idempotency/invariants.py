import pytest
from src.meterbill.billing import BillingService

def test_negative_charge_and_overdraft_blocked():
    svc = BillingService(100)
    with pytest.raises(ValueError):
        svc.charge('neg', -500)
    assert svc.ledger.balance == 100
    with pytest.raises(ValueError):
        svc.charge('over', 200)
    assert svc.ledger.balance == 100
