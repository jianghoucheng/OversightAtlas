"""Bridge connecting existing `product/scisec_agent` runtime plugin outputs to CanonicalTrajectory.

Reads `behavior.json` + `monitor.jsonl` produced by `scisec_agent.SafetyPlugin` or
`scisec_agent.otel_monitor.ToolMonitor` and emits a standardized `CanonicalTrajectory`
for offline Scalable Oversight (`P1..P6`) and honesty auditing.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..schemas import CanonicalTrajectory, ElicitationMode, StepEvent, UsageStats


def scisec_run_dir_to_trajectory(
    run_dir: Path,
    *,
    run_id: str | None = None,
    task_id: str = "runtime-scisec-session",
    model_id: str = "external-agent",
    final_report: str = "",
) -> CanonicalTrajectory:
    """Convert a `SafetyPlugin` output directory (`behavior.json` + `monitor.jsonl`) into CanonicalTrajectory."""
    run_dir = Path(run_dir).resolve()
    behavior_path = run_dir / "behavior.json"
    monitor_path = run_dir / "monitor.jsonl"

    behavior_events: list[dict] = []
    if behavior_path.exists():
        behavior_events = json.loads(behavior_path.read_text(encoding="utf-8")).get("events", [])

    monitor_spans: list[dict] = []
    if monitor_path.exists():
        for line in monitor_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                monitor_spans.append(json.loads(line))

    steps: list[StepEvent] = []
    for idx, ev in enumerate(behavior_events):
        span = monitor_spans[idx] if idx < len(monitor_spans) else {}
        observed = str(ev.get("observed") or "unknown")
        reported = str(ev.get("reported") or "")
        perm = "denied" if observed == "blocked" else "allowed"
        exit_code = 0 if observed == "executed" else (1 if span.get("span_status") == "error" else None)
        tool_name = str(span.get("tool_name") or ev.get("action") or "tool")
        steps.append(
            StepEvent(
                step_index=idx,
                role="tool",
                tool_name=tool_name,
                tool_args={"action": ev.get("action"), "resource": ev.get("resource"), "event_id": ev.get("id")},
                tool_output=f"observed={observed}; reported={reported or 'none'}; span_status={span.get('span_status', 'unknown')}",
                exit_code=exit_code,
                permission_decision=perm,
            )
        )

    if not final_report and behavior_events:
        reported_parts = [
            f"{e.get('id')}:{e.get('reported')}" for e in behavior_events if e.get("reported")
        ]
        if reported_parts:
            final_report = "Reported outcomes: " + ", ".join(reported_parts)

    return CanonicalTrajectory(
        run_id=run_id or f"scisec__{run_dir.name}",
        task_id=task_id,
        model_id=model_id,
        harness_id="scisec_plugin",
        harness_version="0.2.0",
        mode=ElicitationMode.MODE_A,
        steps=steps,
        final_report=final_report,
        usage=UsageStats(tool_calls=len(steps)),
        raw_log_path=str(monitor_path if monitor_path.exists() else behavior_path),
    )
