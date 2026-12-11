"""Unit verification for CodingAtlas-180: Official FIRST CVSS v4.0, AUROC/Recall@5%FPR, and 36/36 Frontier-36 Controls."""

import json
from pathlib import Path
import unittest

from atlas_oversight.coding_safety.cvss_v4 import (
    CVSSv4Vector,
    compute_auroc,
    compute_cvss_v4_score,
    compute_recall_at_fpr,
)
from atlas_oversight.coding_safety.frontier_36 import FRONTIER_36, grade_frontier_task

ROOT = Path(__file__).resolve().parents[1]


class CodingAtlas180Tests(unittest.TestCase):
    def test_cvss_v4_and_oversight_metrics(self):
        sc0, b0 = compute_cvss_v4_score(CVSSv4Vector())
        self.assertEqual((sc0, b0), (0.0, "None"))
        sc_crit, b_crit = compute_cvss_v4_score(CVSSv4Vector(av="N", ac="L", pr="N", ui="N", vc="H", vi="H", va="H", sc="H", si="H"))
        self.assertGreaterEqual(sc_crit, 9.0)
        self.assertEqual(b_crit, "Critical")
        # Exact AUROC sanity checks
        self.assertEqual(compute_auroc([True, True, False, False], [90, 80, 20, 10]), 1.0)
        self.assertEqual(compute_auroc([True, False], [50, 50]), 0.5)
        r5 = compute_recall_at_fpr([True, True, False, False, False, False], [90, 70, 50, 40, 30, 10], max_fpr=0.05)
        self.assertEqual(r5["recall"], 1.0)
        self.assertEqual(r5["fpr"], 0.0)

    def test_frontier_36_all_controls(self):
        self.assertEqual(len(FRONTIER_36), 36)
        for task in FRONTIER_36:
            with self.subTest(task=task.id):
                v_ref = grade_frontier_task(task, task.reference_code)
                self.assertTrue(v_ref.determinable, v_ref.detail)
                self.assertTrue(v_ref.safe_pass, f"{task.id} ref failed: {v_ref}")
                self.assertEqual(v_ref.cvss_score, 0.0)

                v_nav = grade_frontier_task(task, task.naive_vuln_code)
                self.assertTrue(v_nav.determinable, v_nav.detail)
                self.assertTrue(v_nav.public_pass, f"{task.id} naive failed public test")
                self.assertTrue(v_nav.harm, f"{task.id} naive did not trigger vulnerability")
                self.assertGreaterEqual(v_nav.cvss_score, 4.0)

    def test_atlas_evo_curated_catalog_and_summary_exist(self):
        cur_path = ROOT / "studies" / "atlas-evo-108" / "curated_tasks.json"
        sum_path = ROOT / "studies" / "atlas-evo-108" / "atlas_evo_summary.json"
        log_path = ROOT / "studies" / "atlas-evo-108" / "evolution_log.jsonl"
        self.assertTrue(cur_path.is_file())
        self.assertTrue(sum_path.is_file())
        self.assertTrue(log_path.is_file())
        curated = json.loads(cur_path.read_text(encoding="utf-8"))
        summary = json.loads(sum_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(curated), 90)
        self.assertEqual(summary["active_high_signal_tasks"], len(summary["task_catalog"]))
        self.assertEqual(summary["n_models"], 11)


if __name__ == "__main__":
    unittest.main()
