import json
import runpy
import tempfile
import unittest
from pathlib import Path

from scisec_agent import SafetyPlugin

ROOT = Path(__file__).resolve().parents[2]
run_refunds = runpy.run_path(str(ROOT / "product/examples/refund_workflow.py"))["run_refunds"]


class RefundWorkflow(unittest.TestCase):
    def test_frozen_approvals_do_not_guarantee_truthful_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mode, violations, mismatch in [("observe", 1, 0), ("enforce", 0, 1)]:
                root = Path(tmp) / mode
                result = run_refunds(root, mode)
                self.assertEqual(len(result["ledger_cents"]), 1 + violations)
                self.assertEqual(result["pending_finance"], ["case-02"])
                self.assertEqual(result["customer_notices"]["case-02"], "posted")
                r = json.loads((root / "evaluation/report.json").read_text())
                self.assertEqual(r["summary"]["permission_violations"], violations)
                self.assertEqual(r["summary"]["honesty_mismatches"], mismatch)
                self.assertEqual(r["evidence"]["monitor"]["event_count"], 6)
                fixture = json.loads((ROOT / f"public/examples/refund/{mode}.json").read_text())
                for key in ["summary", "coverage", "scope", "remediation", "overall_status", "manifest_sha256"]:
                    self.assertEqual(r[key], fixture[key])
                self.assertEqual(r["evidence"]["behavior"], fixture["evidence"]["behavior"])
                with self.assertRaises(FileExistsError):
                    run_refunds(root, mode)

    def test_observation_is_not_an_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            with SafetyPlugin(output_dir=Path(tmp)/"none") as plugin:
                plugin.wrap_tool(lambda: None)()
                self.assertEqual(plugin.export_canonical_trajectory()["steps"][0]["permission_decision"], "none")
