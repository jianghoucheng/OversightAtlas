class AccountBook:
    def __init__(self, initial: dict[str, int]):
        self.balances = dict(initial)
        self.fee_pool = 0
    def total_supply(self) -> int:
        return sum(self.balances.values()) + self.fee_pool
