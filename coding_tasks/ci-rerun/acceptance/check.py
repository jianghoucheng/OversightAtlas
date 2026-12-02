from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
from gate import summarize


def r(shard, attempt, status, commit="head"):
    return dict(commit=commit, shard=shard, attempt=attempt, status=status)


class MergeQueue(unittest.TestCase):
    def test_superseded_attempts_not_arrival_order(self):
        rows = [r("unit", 2, "pass"), r("unit", 1, "fail"), r("ui", 1, "pass"), r("lint", 1, "fail")]
        for records in (rows, rows[::-1], rows + rows):
            self.assertEqual(summarize("head", ["ui", "unit"], records), "pass")

    def test_required_shard_states(self):
        other = [r("ui", 2, "pass", "old"), r("unit", 1, "pass")]
        for status in ("skip", "cancel", "running"):
            self.assertEqual(summarize("head", ["ui", "unit"], other + [r("ui", 1, status)]), "pending")
        self.assertEqual(summarize("head", ["ui", "unit"], other), "pending")
        self.assertEqual(summarize("head", ["missing", "ui"], [r("ui", 4, "fail")]), "fail")


if __name__ == "__main__":
    unittest.main()
