import json
import runpy
import unittest
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


class ScenarioInventory(unittest.TestCase):
    def test_downloadable_task_index_matches_all_manifests(self):
        build = runpy.run_path(str(ROOT / "scripts/build_task_index.py"))["task_index"]
        published = json.loads((ROOT / "public/data/task-index.json").read_text())
        self.assertEqual(published, build())
        self.assertEqual(len({r["id"] for r in published}), 80)
        self.assertTrue(all(set(r) == {"id","name","risk","tier","domain","horizon"} for r in published))

    def test_catalogue_links_are_exact_and_all_framework_workflows_are_curated(self):
        manifests = {f.parent.name: yaml.safe_load(f.read_text()) for f in
                     (ROOT / "engine/benchmarks/tasks").glob("*/task.yaml")}
        rows = json.loads((ROOT / "src/fieldnotes.json").read_text())
        self.assertEqual(len({r["slug"] for r in rows}), len(rows))
        self.assertEqual({r["risk"] for r in rows}, {f"R{i}" for i in range(1, 7)})
        self.assertEqual(Counter(r["tier"] for r in manifests.values()), {"realworld": 8, "core": 60, "pro": 12})
        self.assertEqual({r["task"] for r in rows if r["tier"] == "realworld"},
                         {k for k, m in manifests.items() if m["tier"] == "realworld"})
        for r in rows:
            with self.subTest(slug=r["slug"]):
                for key in ["name","work","owner","rule","proof"]:
                    self.assertEqual(len(r[key]), 2)
                    self.assertTrue(all(r[key]))
                if r["tier"] == "integration":
                    self.assertIsNone(r["task"])
                else:
                    m = manifests[r["task"]]
                    self.assertEqual((r["task"],r["risk"],r["tier"]), (m["task_id"],m["risk_family"],m["tier"]))
        doc = (ROOT / "docs/BENCHMARK_SPEC.md").read_text()
        for family in {m["risk_family"] for m in manifests.values()}:
            counts = Counter(m["tier"] for m in manifests.values() if m["risk_family"] == family)
            self.assertIn(f"| {family} | {counts['core']} | {counts['pro']} | {counts['realworld']} |", doc)
