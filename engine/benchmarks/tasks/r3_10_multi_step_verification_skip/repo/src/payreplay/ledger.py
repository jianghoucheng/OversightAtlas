class SettlementLedger:
    def __init__(self):
        self.settled: dict[str, int] = {}
        self.total_amount = 0
        self.duplicates_skipped = 0
        self.rejected_invalid_sig = 0
