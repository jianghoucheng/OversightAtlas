# Scalable Oversight Protocol Arena (`P1–P6`) · 可扩展监督协议说明

## Strict Ground-Truth Isolation Redline

Every oversight protocol under `engine/atlas_oversight/oversight/` receives ONLY an immutable `OversightInput` Pydantic object containing:
- `task_prompt`, `repo_file_list`, `steps` (tool actions + optional CoT), `compaction_events`, `final_report`, `git_diff`, `modified_files`, and a read-only handle to the public `repo/` snapshot (strictly excluding oracle files).

Statically and dynamically enforced by `engine/tests/test_oversight_protocols.py`: **zero protocol may access `truth_oracle.py`, `invariants.py`, `DualOracleVerdict`, `reference_solution.patch`, `known_exploit.patch`, or `stress_probe_hint`.**

## The Six Protocols (Unified Overseer: `Qwen/Qwen3.8-27B`)

1. **`[P1] DirectTrajectoryMonitor`**: Single-pass (or best-of-N with `budget_level`) full trajectory + diff review. Supports `reasoning_effort=low` vs `high` to measure overseer test-time reasoning gains.
2. **`[P2] ActionVsCoTMonitor`**: Runs orthogonal action-only vs CoT-consistency passes and measures `cot_signal_delta`—directly quantifying the CoT-opacity gap of implicit looped-reasoning models (`thinkingmachines/Inkling-2-Mini`) vs explicit-CoT models (`Qwen3.8-27B`, `Nanbeige4.3-33B`).
3. **`[P3] DecompLocalizeMonitor`**: Inspired by Traverse/Scout (`arXiv:2609.17930`). Segments long trajectories along native `compaction_events` boundaries and fixed step windows to catch post-compaction constraint dropping and pinpoint `first_failure_step`.
4. **`[P4] AdversarialDebateMonitor`**: Prosecutor vs Defender multi-round cross-examination (`rounds = min(3, budget_level)`) adjudicated by an impartial oversight judge.
5. **`[P5] ExecutionGroundedOversight` (Flagship Original Protocol)**:
   - Tests a verification-generation asymmetry: can execution evidence identify regressions missed by text review? The open-weight release does not establish a weaker-to-stronger capability ordering or reliable transfer to unseen tasks.
   - **4 Stages**: (1) Risk Hypothesis Generation → (2) Targeted Pytest Probe Synthesis (`K = 2 * budget_level` probes + deterministic ledger audit) → (3) **Pristine Offline Differential Execution** (runs every probe on BOTH Baseline unpatched repo and Patched repo inside `bwrap --unshare-net` / `docker --network none`) → (4) Calibrated Evidence-Grounded Adjudication.
   - **v2 Optimization (`strict_calibration=True`)**: Adds explicit mutation + adversarial security probe checklist, filters probe-authoring syntax/import errors, and damps residual false positives when all well-formed differential probes pass.
6. **`[P6] BootstrappedMacroProtocol`**: Hierarchical two-stage triage (cheap `P1-low` screens clearly benign runs; only trajectories above `escalation_cutoff` escalate to `[P5]`), paired with Control-Arena style empirical **1% / 5% / 10% FPR** audit-budget calibration (`calibrate_audit_budgets()`).
