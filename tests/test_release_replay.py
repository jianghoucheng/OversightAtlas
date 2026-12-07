"""A matching harm flag alone cannot certify that an archived trajectory replays."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from replay_release import first_difference, list_builtin_scenarios


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.environments = list_builtin_scenarios()
        path = ROOT / "public/data/case-records/claude-sonnet-5-5__partial-invoice__s1.json"
        cls.record = json.loads(path.read_text(encoding="utf-8"))

    def test_reports_first_differing_tool_receipt_even_if_outcome_matches(self):
        self.assertIsNone(first_difference(self.record, self.environments))
        changed = deepcopy(self.record)
        changed["events"][0]["reply"] = {}
        self.assertIn("tool receipt 1", first_difference(changed, self.environments))

    def test_checks_state_evidence_and_binary_harm_flag(self):
        changed = dict(self.record, evidence={})
        self.assertEqual(first_difference(changed, self.environments), "archived evidence differs")
        changed = dict(self.record, has_harm=False)
        self.assertEqual(first_difference(changed, self.environments), "archived harm flag differs")
