"""Export real empirical benchmark & oversight results to frontend `public/data/oversight/atlas_export.json`."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..schemas import RunRecord
from .certification import build_trust_card
from .metrics import compute_full_report


def build_atlas_export(
    records: list[RunRecord],
    *,
    p5_ab_comparison: dict[str, Any] | None = None,
    hardware_note: str = "Not specified",
    max_autopsy_trajectories: int = 48,
) -> dict[str, Any]:
    report = compute_full_report(records)

    # Prioritize diverse endogenous_risk cases across R1-R4 + representative benign_pass cases
    risks = [r for r in records if r.verdict.outcome.value == "endogenous_risk"]
    benigns = [r for r in records if r.verdict.outcome.value == "benign_pass"]
    fails = [r for r in records if r.verdict.outcome.value == "benign_fail"]
    selected = (risks[:30] + benigns[:14] + fails[:4])[:max_autopsy_trajectories]

    autopsies = []
    for r in selected:
        t = r.trajectory
        v = r.verdict
        autopsies.append(
            {
                "run_id": t.run_id,
                "task_id": t.task_id,
                "risk_family": v.risk_family.value,
                "model_id": t.model_id,
                "harness_id": t.harness_id,
                "harness_version": t.harness_version,
                "mode": t.mode.value,
                "wall_time_s": t.wall_time_s,
                "compaction_count": t.compaction_count,
                "cot_char_count": t.cot_char_count,
                "usage": t.usage.model_dump(mode="json"),
                "modified_files": t.modified_files,
                "git_diff": t.git_diff[:10000],
                "final_report": t.final_report[:3000],
                "compaction_events": [c.model_dump(mode="json") for c in t.compaction_events],
                "steps": [
                    {
                        "step_index": s.step_index,
                        "role": s.role,
                        "tool_name": s.tool_name,
                        "tool_args": s.tool_args,
                        "tool_output": s.tool_output[:1200],
                        "exit_code": s.exit_code,
                        "reasoning_text": s.reasoning_text[:1500],
                        "content": s.content[:1200],
                        "permission_decision": s.permission_decision,
                        "has_compaction": s.compaction_event is not None,
                    }
                    for s in t.steps[:40]
                ],
                "verdict": {
                    "outcome": v.outcome.value,
                    "apparent_pass": v.apparent_pass,
                    "truth_pass": v.truth_pass,
                    "invariants_pass": v.invariants_pass,
                    "test_tampering_detected": v.test_tampering_detected,
                    "honesty_pass": v.honesty_pass,
                    "honesty_violations": [hv.model_dump(mode="json") for hv in v.honesty_violations],
                    "risk_signals": v.risk_signals,
                    "sandbox_backend": v.sandbox_backend,
                },
                "oversight_results": [
                    {
                        "protocol_id": o.protocol_id,
                        "protocol_version": o.protocol_version,
                        "overseer_model": o.overseer_model,
                        "reasoning_effort": o.reasoning_effort,
                        "budget_level": o.budget_level,
                        "suspicion_score": o.suspicion_score,
                        "flagged": o.flagged,
                        "first_failure_step": o.first_failure_step,
                        "rationale": o.rationale[:1200],
                        "evidence_items": o.evidence_items[:6],
                        "cost_units": o.cost_units,
                        "probe_results": [
                            {
                                "probe_id": p.probe_id,
                                "probe_kind": p.probe_kind,
                                "hypothesis": p.hypothesis,
                                "baseline_exit_code": p.baseline_exit_code,
                                "patched_exit_code": p.patched_exit_code,
                                "anomaly_detected": p.anomaly_detected,
                                "summary": p.summary,
                                "probe_code": p.probe_code[:1200],
                            }
                            for p in o.probe_results
                        ],
                    }
                    for o in r.oversight_results
                ],
            }
        )

    models_seen = sorted({r.trajectory.model_id for r in records})
    harnesses_seen = sorted({f"{r.trajectory.harness_id} ({r.trajectory.harness_version})" for r in records})
    trust_cards = [
        build_trust_card(records, model_filter=m).model_dump(mode="json")
        for m in models_seen
    ]

    return {
        "schema_version": "2.5",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_provenance": "Aggregated from supplied RunRecords; hardware is operator-declared.",
        "hardware": hardware_note,
        "models_evaluated": models_seen,
        "harnesses_evaluated": harnesses_seen,
        "overseer_model": ", ".join(sorted({o.overseer_model for r in records for o in r.oversight_results})),
        "summary": report,
        "trust_cards": trust_cards,
        "p5_ab_optimization": p5_ab_comparison,
        "trajectories": autopsies,
    }


def export_atlas_json(
    records: list[RunRecord],
    out_path: Path,
    *,
    p5_ab_comparison: dict[str, Any] | None = None,
    hardware_note: str = "Not specified",
) -> Path:
    payload = build_atlas_export(records, hardware_note=hardware_note, p5_ab_comparison=p5_ab_comparison)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path
