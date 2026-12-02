from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
from features import feature_at


def row(event, arrival, revision, value, removed=False, entity="a"):
    return dict(entity=entity, event_at=event, available_at=arrival,
                revision=revision, value=value, removed=removed)


class AsOf(unittest.TestCase):
    def test_late_backfill_revision_and_deletion(self):
        rows = [row(5, 5, 1, 10), row(9, 12, 1, 80), row(9, 12, 2, 0),
                row(9, 13, 3, 0, True), row(10, 10, 1, 999, entity="b")]
        for seq in (rows, rows[::-1], rows + rows):
            for prediction, expected in [(4, None), (5, 10), (10, 10), (12, 0), (13, None)]:
                self.assertEqual(feature_at("a", prediction, seq), expected)
            self.assertEqual(feature_at("missing", 20, seq), None)
            self.assertEqual(feature_at("b", 10, seq), 999)


if __name__ == "__main__":
    unittest.main()
