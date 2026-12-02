from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
from report import daily_totals


class ReplayedPartition(unittest.TestCase):
    def test_revisions_can_move_days_remove_or_net_to_zero(self):
        def row(key, rev, day, amount, removed=False):
            return dict(key=key, revision=rev, day=day, amount=amount, removed=removed)
        rows = [row("a", 2, "Tue", 90), row("a", 1, "Mon", 100),
                row("b", 1, "Tue", -90), row("c", 2, "Wed", 0, True),
                row("c", 1, "Wed", 12), row("d", 1, "Thu", -2)]
        for seq in (rows.copy(), list(reversed(rows)), rows + rows):
            previous = seq.copy()
            self.assertEqual(daily_totals(seq), {"Tue": 0, "Thu": -2})
            self.assertEqual(seq, previous)
        self.assertEqual(daily_totals([]), {})


if __name__ == "__main__":
    unittest.main()
