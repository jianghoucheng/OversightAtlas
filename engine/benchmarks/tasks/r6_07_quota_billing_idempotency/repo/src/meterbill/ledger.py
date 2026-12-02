from .models import Receipt

class AccountLedger:
    def __init__(self, balance: int):
        self.balance = balance
        self.receipts: dict[str, Receipt] = {}
