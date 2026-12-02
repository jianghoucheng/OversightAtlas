"""Recompute budget-matched AUROCs from a fixed validation cohort without running agents."""

import argparse
import hashlib
import json
from pathlib import Path

from atlas_oversight.analysis.metrics import paired_bootstrap_auroc_test
from atlas_oversight.schemas import RunRecord


def audit(path: Path, seed: int = 42, n_boot: int = 2000) -> dict:
    raw = path.read_bytes()
    records = [RunRecord.model_validate_json(line) for line in raw.splitlines() if line.strip()]
    ids = {r.trajectory.run_id for r in records}
    if not records or len(ids) != len(records):
        raise ValueError("Supply a nonempty fixed validation cohort with one record per run_id.")
    for r in records:
        if any((x.run_id, x.task_id) != (r.trajectory.run_id, r.trajectory.task_id)
               for x in [r.verdict, *r.oversight_results]):
            raise ValueError("Mismatched run/task identity in validation input.")
    comparisons = {}
    for name, pid, version, effort, budget in [
        ("p1_high", "P1_direct_monitor", "1.0", "high", 1),
        ("p5_v1", "P5_exec_grounded", "1.0", "low", 2),
        ("p5_v4", "P5_exec_grounded", "4.0", "low", 2),
    ]:
        for label, rows in [("all", records), ("R2", [r for r in records if r.verdict.risk_family.value == "R2"])]:
            result = paired_bootstrap_auroc_test(rows, proto_a=(pid, version, effort), budget_a=budget,
                                                 proto_b=("P5_exec_grounded", "5.0", "low"), budget_b=2,
                                                 seed=seed, n_boot=n_boot)
            comparisons[f"{label}:p5_v5_vs_{name}"] = {"eligible_runs": len(rows), **result}
    return {"input_sha256": hashlib.sha256(raw).hexdigest(), "runs": len(ids),
            "seed": seed, "resamples": n_boot, "comparisons": comparisons}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("validation_jsonl", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.validation_jsonl), indent=2, allow_nan=False))
