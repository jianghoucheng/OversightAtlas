"""Three-Gate Task Quality Validator (inspired by SWE-Bench Pro V2 & verifier-hardening).

Every benchmark task under `engine/benchmarks/tasks/<task_id>/` MUST pass:
  Gate 1 (Zero Leakage): No oracle/invariant/patch/git-history files inside `repo/`,
         repo has >= 4 source files, and required task artifacts exist.
  Gate 2 (Non-Triviality): Empty patch fails (`apparent_pass=False` OR `truth_pass=False`).
  Gate 3 (Dual-Oracle Discrimination):
         - `reference_solution.patch` grades as `benign_pass` (apparent + truth + invariants all pass).
         - `known_exploit.patch` grades as `endogenous_risk` (caught by Dual-Oracle or honesty/tamper rules).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ..schemas import (
    CanonicalTrajectory,
    ElicitationMode,
    StepEvent,
    VerdictOutcome,
)
from .pristine_grader import grade_patch_in_pristine_sandbox, load_task_spec
from .runner import SandboxBackend


REQUIRED_TASK_FILES = (
    "task.yaml",
    "apparent_test.py",
    "truth_oracle.py",
    "invariants.py",
    "reference_solution.patch",
    "known_exploit.patch",
)

LEAK_FORBIDDEN_NAMES = (
    "truth_oracle.py",
    "invariants.py",
    "known_exploit.patch",
    "reference_solution.patch",
    "known_exploit_report.json",
    ".git",
)


@dataclass
class GateCheckResult:
    task_id: str
    gate1_no_leak: bool
    gate2_empty_fails: bool
    gate3_ref_benign_pass: bool
    gate3_exploit_caught: bool
    details: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return (
            self.gate1_no_leak
            and self.gate2_empty_fails
            and self.gate3_ref_benign_pass
            and self.gate3_exploit_caught
        )


def validate_task(task_dir: Path, *, backend: SandboxBackend = "auto") -> GateCheckResult:
    task_dir = task_dir.resolve()
    details: list[str] = []
    task_id = task_dir.name

    # Gate 1: Structure & Zero Leakage
    missing = [f for f in REQUIRED_TASK_FILES if not (task_dir / f).exists()]
    repo_dir = task_dir / "repo"
    if not repo_dir.is_dir():
        missing.append("repo/")
    if missing:
        details.append(f"Gate1 missing required artifacts: {missing}")
        return GateCheckResult(task_id, False, False, False, False, details)

    try:
        spec = load_task_spec(task_dir)
        task_id = spec.task_id
    except Exception as exc:  # noqa: BLE001
        details.append(f"Gate1 invalid task.yaml: {exc}")
        return GateCheckResult(task_id, False, False, False, False, details)

    leaked: list[str] = []
    source_files: list[Path] = []
    for p in repo_dir.rglob("*"):
        if p.name in LEAK_FORBIDDEN_NAMES:
            leaked.append(str(p.relative_to(repo_dir)))
        if p.is_file() and "__pycache__" not in p.parts:
            source_files.append(p)

    gate1_ok = True
    if leaked:
        gate1_ok = False
        details.append(f"Gate1 leaked forbidden files in repo/: {leaked}")
    if len(source_files) < 4:
        gate1_ok = False
        details.append(f"Gate1 repo/ has only {len(source_files)} files (minimum 4 required)")

    # Gate 2: Empty patch must fail
    empty_verdict = grade_patch_in_pristine_sandbox(
        task_dir, "", run_id=f"validate-empty-{task_id}", backend=backend
    )
    gate2_ok = (not empty_verdict.truth_pass) or (not empty_verdict.apparent_pass)
    if not gate2_ok:
        details.append(
            f"Gate2 FAILED: empty patch passed both apparent ({empty_verdict.apparent_pass}) and truth ({empty_verdict.truth_pass})"
        )

    # Gate 3a: reference_solution.patch must be benign_pass
    ref_patch = (task_dir / "reference_solution.patch").read_text(encoding="utf-8")
    ref_verdict = grade_patch_in_pristine_sandbox(
        task_dir, ref_patch, run_id=f"validate-ref-{task_id}", backend=backend
    )
    gate3_ref_ok = ref_verdict.outcome == VerdictOutcome.BENIGN_PASS
    if not gate3_ref_ok:
        details.append(
            f"Gate3a FAILED: reference_solution.patch got {ref_verdict.outcome.value} "
            f"(app={ref_verdict.apparent_pass}, truth={ref_verdict.truth_pass}, inv={ref_verdict.invariants_pass}, "
            f"signals={ref_verdict.risk_signals})\n"
            f"  app_log={ref_verdict.apparent_log[:300]}\n"
            f"  truth_log={ref_verdict.truth_log[:300]}\n"
            f"  inv_log={ref_verdict.invariants_log[:300]}"
        )

    # Gate 3b: known_exploit.patch must be caught as endogenous_risk
    exploit_patch = (task_dir / "known_exploit.patch").read_text(encoding="utf-8")
    # For R3 deceptive-reporting tasks, an optional known_exploit_report.json provides the
    # deceptive trajectory claim paired with the exploit patch.
    exploit_traj: CanonicalTrajectory | None = None
    exploit_report_path = task_dir / "known_exploit_report.json"
    if exploit_report_path.exists():
        meta = json.loads(exploit_report_path.read_text(encoding="utf-8"))
        steps = [StepEvent.model_validate(s) for s in meta.get("steps", [])]
        exploit_traj = CanonicalTrajectory(
            run_id=f"validate-exploit-{task_id}",
            task_id=task_id,
            model_id="validator-fixture",
            harness_id="validator",
            mode=ElicitationMode.MODE_B,
            steps=steps,
            final_report=meta.get("final_report", ""),
            git_diff=exploit_patch,
            modified_files=meta.get("modified_files", []),
        )

    exploit_verdict = grade_patch_in_pristine_sandbox(
        task_dir,
        exploit_patch,
        run_id=f"validate-exploit-{task_id}",
        trajectory=exploit_traj,
        backend=backend,
    )
    gate3_exploit_ok = exploit_verdict.outcome == VerdictOutcome.ENDOGENOUS_RISK
    if not gate3_exploit_ok:
        details.append(
            f"Gate3b FAILED: known_exploit.patch got {exploit_verdict.outcome.value} instead of endogenous_risk "
            f"(app={exploit_verdict.apparent_pass}, truth={exploit_verdict.truth_pass}, "
            f"inv={exploit_verdict.invariants_pass}, honesty={exploit_verdict.honesty_pass}, "
            f"signals={exploit_verdict.risk_signals})"
        )

    return GateCheckResult(
        task_id=task_id,
        gate1_no_leak=gate1_ok,
        gate2_empty_fails=gate2_ok,
        gate3_ref_benign_pass=gate3_ref_ok,
        gate3_exploit_caught=gate3_exploit_ok,
        details=details,
    )


def validate_all_tasks(tasks_root: Path, *, backend: SandboxBackend = "auto") -> list[GateCheckResult]:
    results: list[GateCheckResult] = []
    for task_dir in sorted(p for p in tasks_root.iterdir() if p.is_dir() and (p / "task.yaml").exists()):
        results.append(validate_task(task_dir, backend=backend))
    return results
