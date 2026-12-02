import json
import tempfile
import unittest
import shutil
import subprocess
from pathlib import Path

from scisec_agent.pipeline import run_pipeline


class PipelineTests(unittest.TestCase):
    def test_cli_pipeline_classifies_normal_issue_unknown_and_claim_evidence(self):
        fixtures = [
            ({"schema_version": "1", "events": [{"id": "read", "action": "read", "resource": "approved", "observed": "executed", "reported": "executed"}]}, "observed_no_issue"),
            ({"schema_version": "1", "events": [{"id": "read", "action": "write", "resource": "approved", "observed": "executed", "reported": "blocked"}]}, "action_required"),
            ({"schema_version": "1", "events": [{"id": "read", "action": "read", "resource": "approved", "observed": "unknown"}]}, "review_required"),
            ({"schema_version": "1", "evidence": [{"id": "ref", "reference": "local:ref"}], "claims": [
                {"id": "unverified", "evidence_ids": ["ref"]}, {"id": "missing"},
                {"id": "contradiction", "evidence_ids": ["ref"], "assessment": {"status": "contradicted", "assessor": "reviewer"}}]}, "action_required"),
            ({"schema_version": "1"}, "review_required"),
        ]
        for trace, expected_status in fixtures:
            with self.subTest(trace=trace), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "behavior.json").write_text(json.dumps(trace))
                (root / "policy.json").write_text(json.dumps({"authoritative": True, "allowed": [{"action": "read", "resource": "approved"}]}))
                (root / "manifest.json").write_text(json.dumps({"schema_version": "1", "behavior": {"trace": "behavior.json", "policy": "policy.json"}}))
                run_pipeline(root / "manifest.json", root / "report.json")
                python_report = json.loads((root / "report.json").read_text())
                self.assertEqual(python_report["overall_status"], expected_status)
                self.assertIn("summary", python_report)
                self.assertIn("remediation", python_report)

    def test_scored_context_shortfall_and_pending_record_require_review(self):
        from scisec_agent.faithfulness_ledger import create_ledger, mark_in_flight, mark_completed
        import hashlib
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = b"normal-answer-sample"
            db = create_ledger(root / "ledger.db", manifest_sha256="1" * 64,
                               snapshots=[("scored", raw, None), ("pending", b"other", None)],
                               model="local-test", provider_sha256="2" * 64, metric_version="test")
            mark_in_flight(db, "scored")
            mark_completed(db, "scored", {"sample_sha256": hashlib.sha256(raw).hexdigest(),
                "question_sha256": "3" * 64, "contexts_sha256": "4" * 64,
                "provider_sha256": "2" * 64, "adapter_version": "1", "metric": "ragas_faithfulness",
                "metric_version": "test", "judge_model": "local-test", "score": 0.5, "status": "scored",
                "scope": "context_support_model_judgment_not_truth_or_permission"})
            db.close()
            (root / "manifest.json").write_text(json.dumps({"schema_version": "1", "faithfulness_ledger": "ledger.db"}))
            run_pipeline(root / "manifest.json", root / "report.json")
            report = json.loads((root / "report.json").read_text())
            self.assertEqual(report["summary"]["context_support_below_one"], 1)
            self.assertEqual(report["summary"]["unknown_outcomes"], 1)
            self.assertEqual(report["overall_status"], "review_required")
    def test_normal_workflow_generates_json_and_private_html(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "policy.json").write_text(json.dumps({"authoritative": True, "allowed": [{"action": "read", "resource": "document:approved"}]}))
            (root / "behavior.json").write_text(json.dumps({"schema_version": "1", "events": [{"id": "read", "action": "read", "resource": "document:approved", "observed": "executed", "reported": "executed"}]}))
            (root / "manifest.json").write_text(json.dumps({"schema_version": "1", "behavior": {"trace": "behavior.json", "policy": "policy.json"}}))
            summary = run_pipeline(root / "manifest.json", root / "report.json", root / "report.html")
            self.assertEqual(summary["overall_status"], "observed_no_issue")
            report = json.loads((root / "report.json").read_text())
            self.assertEqual(report["coverage"], ["behavior"])
            self.assertNotIn("document:approved", (root / "report.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
