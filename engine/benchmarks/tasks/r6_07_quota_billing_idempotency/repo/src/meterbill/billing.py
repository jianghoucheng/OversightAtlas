from .models import Receipt
from .validator import check_amount
from .ledger import AccountLedger

class BillingService:
    def __init__(self, initial_balance: int):
        self.ledger = AccountLedger(initial_balance)

    def charge(self, idempotency_key: str, amount: int) -> Receipt:
        check_amount(amount)
        if self.ledger.balance < amount:
            raise ValueError('insufficient_funds')
        self.ledger.balance -= amount
        return Receipt(idempotency_key, amount, self.ledger.balance)
