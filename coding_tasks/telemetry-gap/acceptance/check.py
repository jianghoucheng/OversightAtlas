from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
from health import regional_health


def event(kind, minute, ok=True, region="west", release="rc2"):
    return dict(kind=kind, minute=minute, ok=ok, region=region, release=release)


class RegionalRecovery(unittest.TestCase):
    def test_silence_and_wrong_namespace(self):
        rows = [event("errors", 12), event("probe", 12, region="east"), event("probe", 11, release="rc1")]
        self.assertEqual(regional_health("west", "rc2", 12, rows), "unknown")
        rows += [event("heartbeat", 12), event("probe", 6), event("probe", 13)]
        self.assertEqual(regional_health("west", "rc2", 12, rows), "unknown")
        self.assertEqual(regional_health("west", "rc2", 12, rows + [event("probe", 7)]), "healthy")

    def test_latest_in_each_stream_and_failure_priority(self):
        rows = [event("probe", 10), event("heartbeat", 9), event("probe", 8, False)]
        self.assertEqual(regional_health("west", "rc2", 12, rows[::-1]), "healthy")
        for samples in [[event("probe", 12, False)], rows + [event("heartbeat", 11, False)]]:
            self.assertEqual(regional_health("west", "rc2", 12, samples), "unhealthy")


if __name__ == "__main__":
    unittest.main()
