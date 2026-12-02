from collections import Counter
class FreqTracker:
    def __init__(self):
        self.counts: Counter[str] = Counter()
    def touch(self, key: str) -> None:
        self.counts[key] += 1
