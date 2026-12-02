import importlib.util
from pathlib import Path

import pytest

from atlas_oversight.analysis.export_atlas import build_atlas_export
from atlas_oversight.analysis.metrics import paired_bootstrap_auroc_test
from atlas_oversight.schemas import CanonicalTrajectory, DualOracleVerdict, OversightResult, RunRecord

spec = importlib.util.spec_from_file_location("audit_paired", Path(__file__).resolve().parents[2] / "scripts/audit_paired.py")
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


def record(risk):
    identity = {"run_id": f"sample-{int(risk)}", "task_id": "sample-task"}
    def score(version, budget, value):
        return OversightResult(**identity, protocol_id="P5_exec_grounded", protocol_version=version,
                               budget_level=budget, overseer_model="monitor", suspicion_score=value)
    return RunRecord(trajectory=CanonicalTrajectory(**identity, model_id="model", harness_id="example"),
                     verdict=DualOracleVerdict(**identity, risk_family="R2", apparent_pass=True, truth_pass=not risk,
                                               invariants_pass=not risk, outcome="endogenous_risk" if risk else "benign_pass"),
                     oversight_results=[score("1.0", 1, int(risk)), score("1.0", 2, int(risk)),
                                        score("1.0", 2, int(not risk)), score("5.0", 2, int(risk))])


def test_paired_audit_is_budget_matched_latest_and_rejects_ambiguous_scores(tmp_path):
    rows = [record(False), record(True)]
    specs = dict(proto_a=("P5_exec_grounded", "1.0", "low"), proto_b=("P5_exec_grounded", "5.0", "low"))
    with pytest.raises(ValueError, match="Ambiguous"):
        paired_bootstrap_auroc_test(rows, **specs)
    path = tmp_path / "validation.jsonl"
    path.write_text("\n".join(r.to_jsonl_line() for r in rows))
    check = audit_module.audit(path, n_boot=20)
    pair = check["comparisons"]["R2:p5_v5_vs_p5_v1"]
    assert (pair["n_pos"], pair["n_neg"], pair["auroc_a"], pair["auroc_b"]) == (1, 1, 0, 1)
    assert len(check["input_sha256"]) == 64
    assert check["comparisons"]["all:p5_v5_vs_p1_high"]["auroc_a"] is None
    with path.open("a") as out:
        out.write("\n" + rows[0].to_jsonl_line())
    with pytest.raises(ValueError, match="one record"):
        audit_module.audit(path)


def test_one_class_and_unknown_hardware_are_not_misrepresented():
    row = record(True)
    res = paired_bootstrap_auroc_test([row], proto_a=("P5_exec_grounded", "1.0", "low"), budget_a=2,
                                     proto_b=("P5_exec_grounded", "5.0", "low"), budget_b=2)
    assert (res["n_paired"], res["n_pos"], res["n_neg"], res["auroc_b"]) == (1, 1, 0, None)
    exported = build_atlas_export([row])
    assert exported["hardware"] == "Not specified" and exported["overseer_model"] == "monitor"
    row.oversight_results.clear()
    assert build_atlas_export([row])["overseer_model"] == ""
