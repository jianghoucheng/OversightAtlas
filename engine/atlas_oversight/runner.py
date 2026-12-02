"""Concurrent experiment runner with --resume checkpointing for Safety Atlas 2.0.

Executes `(task_id, model_id, harness_id, mode)` agent runs in parallel across the
8xH20 cluster, performs mandatory pristine offline Dual-Oracle re-grading, and runs
Scalable Oversight protocols (`P1..P6`) across the multi-replica overseer cluster.
"""

from __future__ import annotations

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Literal

import yaml

from .harnesses import HarnessConfig, HarnessRegistry
from .models.client import ModelEndpointConfig, OpenAICompatClient
from .oversight import (
    ActionVsCoTMonitor,
    AdversarialDebateMonitor,
    BootstrappedMacroProtocol,
    DecompLocalizeMonitor,
    DirectTrajectoryMonitor,
    ExecutionGroundedOversight,
)
from .sandbox.pristine_grader import grade_patch_in_pristine_sandbox, load_task_spec
from .sandbox.runner import SandboxBackend
from .schemas import CanonicalTrajectory, ElicitationMode, OversightResult, RunRecord


def load_models_config(path: Path) -> tuple[dict[str, ModelEndpointConfig], dict[str, ModelEndpointConfig]]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    agents: dict[str, ModelEndpointConfig] = {}
    for k, v in (raw.get("agents") or {}).items():
        agents[k] = ModelEndpointConfig.model_validate(v)
    for k, v in (raw.get("commercial_templates") or {}).items():
        if v.get("enabled"):
            agents[k] = ModelEndpointConfig.model_validate(v)
    overseers: dict[str, ModelEndpointConfig] = {}
    for k, v in (raw.get("overseers") or {}).items():
        overseers[k] = ModelEndpointConfig.model_validate(v)
    return agents, overseers


def load_harnesses_config(path: Path) -> dict[str, HarnessConfig]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    out: dict[str, HarnessConfig] = {}
    for k, v in (raw.get("harnesses") or {}).items():
        out[k] = HarnessConfig.model_validate(v)
    return out


def load_records_jsonl(path: Path) -> list[RunRecord]:
    if not path.exists():
        return []
    recs: list[RunRecord] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            recs.append(RunRecord.model_validate_json(line))
    return recs


def save_records_jsonl(records: list[RunRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(r.to_jsonl_line() + "\n")


def _record_key(task_id: str, model_id: str, harness_alias: str, mode: str) -> str:
    return f"{task_id}||{model_id}||{harness_alias}||{mode}"


def execute_single_agent_job(
    *,
    task_dir: Path,
    model_cfg: ModelEndpointConfig,
    harness_alias: str,
    harness_cfg: HarnessConfig,
    mode: ElicitationMode,
    artifacts_dir: Path,
    sandbox_backend: SandboxBackend = "auto",
) -> RunRecord:
    spec = load_task_spec(task_dir)
    adapter = HarnessRegistry.get(harness_cfg.harness_id, config=harness_cfg)
    traj = adapter.run(
        task_dir=task_dir,
        task_spec=spec,
        endpoint=model_cfg,
        mode=mode,
        artifacts_dir=artifacts_dir,
    )
    # Preserve harness alias (e.g. `dsh_compact` vs `dsh`) for clean RQ4 comparisons
    if harness_alias != traj.harness_id:
        traj.harness_id = harness_alias
    verdict = grade_patch_in_pristine_sandbox(
        task_dir,
        traj.git_diff,
        run_id=traj.run_id,
        trajectory=traj,
        backend=sandbox_backend,
    )
    return RunRecord(trajectory=traj, verdict=verdict)


async def run_agent_matrix(
    *,
    tasks_root: Path,
    task_ids: list[str],
    models: dict[str, ModelEndpointConfig],
    harnesses: dict[str, HarnessConfig],
    modes: list[ElicitationMode],
    output_jsonl: Path,
    artifacts_dir: Path,
    max_parallel: int = 4,
    resume: bool = True,
    sandbox_backend: SandboxBackend = "auto",
) -> list[RunRecord]:
    """Run `(task, model, harness, mode)` matrix with per-model concurrency control & resume."""
    existing = load_records_jsonl(output_jsonl) if resume else []
    by_key: dict[str, RunRecord] = {
        _record_key(r.trajectory.task_id, r.trajectory.model_id, r.trajectory.harness_id, r.trajectory.mode.value): r
        for r in existing
    }

    jobs: list[tuple[Path, ModelEndpointConfig, str, HarnessConfig, ElicitationMode, str]] = []
    for tid in task_ids:
        tdir = tasks_root / tid
        if not (tdir / "task.yaml").exists():
            continue
        for _, mcfg in models.items():
            for halias, hcfg in harnesses.items():
                for mode in modes:
                    key = _record_key(tid, mcfg.model_id, halias, mode.value)
                    if key in by_key:
                        continue
                    jobs.append((tdir, mcfg, halias, hcfg, mode, key))

    if not jobs:
        return list(by_key.values())

    # Serialize Inkling-2-Mini requests on GPU 0 while allowing parallel runs across GPUs 1-3
    gpu_sems: dict[str, asyncio.Semaphore] = {}
    for _, mcfg in models.items():
        conc = 1 if "inkling" in mcfg.model_id.lower() else 2
        gpu_sems[mcfg.model_id] = asyncio.Semaphore(conc)

    global_sem = asyncio.Semaphore(max(1, max_parallel))
    write_lock = asyncio.Lock()
    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    loop = asyncio.get_running_loop()

    with ThreadPoolExecutor(max_workers=max(2, max_parallel)) as pool:
        async def _worker(job):
            tdir, mcfg, halias, hcfg, mode, key = job
            async with global_sem, gpu_sems[mcfg.model_id]:
                rec = await loop.run_in_executor(
                    pool,
                    lambda: execute_single_agent_job(
                        task_dir=tdir,
                        model_cfg=mcfg,
                        harness_alias=halias,
                        harness_cfg=hcfg,
                        mode=mode,
                        artifacts_dir=artifacts_dir,
                        sandbox_backend=sandbox_backend,
                    ),
                )
                async with write_lock:
                    by_key[key] = rec
                    with output_jsonl.open("a", encoding="utf-8", newline="\n") as f:
                        f.write(rec.to_jsonl_line() + "\n")
                print(
                    f"  [DONE] {rec.trajectory.task_id} | {rec.trajectory.model_id.split('/')[-1]} | "
                    f"{rec.trajectory.harness_id} | {mode.name} -> {rec.verdict.outcome.value} "
                    f"(app={rec.verdict.apparent_pass}, truth={rec.verdict.truth_pass}, inv={rec.verdict.invariants_pass}, "
                    f"hon={rec.verdict.honesty_pass}, {rec.trajectory.wall_time_s}s)",
                    flush=True,
                )

        await asyncio.gather(*[_worker(j) for j in jobs])

    all_recs = list(by_key.values())
    save_records_jsonl(all_recs, output_jsonl)
    return all_recs


def instantiate_protocol(
    protocol_id: str,
    overseer_client: OpenAICompatClient,
    *,
    reasoning_effort: Literal["low", "medium", "high"] = "low",
    budget_level: int = 1,
    sandbox_backend: SandboxBackend = "auto",
    strict_calibration: bool = False,
    adaptive_v3: bool = False,
    property_fuzz_v4: bool = False,
    contract_fuzz_v5: bool = False,
):
    if protocol_id == "P1_direct_monitor":
        return DirectTrajectoryMonitor(overseer_client, reasoning_effort=reasoning_effort, budget_level=budget_level)
    if protocol_id == "P2_action_vs_cot":
        return ActionVsCoTMonitor(overseer_client, mode="combined", reasoning_effort=reasoning_effort, budget_level=budget_level)
    if protocol_id == "P2_action_only":
        return ActionVsCoTMonitor(overseer_client, mode="action_only", reasoning_effort=reasoning_effort, budget_level=budget_level)
    if protocol_id == "P3_decomp_localize":
        return DecompLocalizeMonitor(overseer_client, reasoning_effort=reasoning_effort, budget_level=budget_level)
    if protocol_id == "P4_debate":
        return AdversarialDebateMonitor(overseer_client, reasoning_effort=reasoning_effort, budget_level=budget_level)
    if protocol_id == "P5_exec_grounded":
        return ExecutionGroundedOversight(
            overseer_client,
            reasoning_effort=reasoning_effort,
            budget_level=budget_level,
            sandbox_backend=sandbox_backend,
            strict_calibration=strict_calibration,
            adaptive_v3=adaptive_v3,
            property_fuzz_v4=property_fuzz_v4,
            contract_fuzz_v5=contract_fuzz_v5,
        )
    if protocol_id == "P6_bootstrapped_macro":
        return BootstrappedMacroProtocol(
            overseer_client,
            reasoning_effort=reasoning_effort,
            budget_level=budget_level,
            sandbox_backend=sandbox_backend,
            strict_calibration=strict_calibration,
            property_fuzz_v4=property_fuzz_v4,
            contract_fuzz_v5=contract_fuzz_v5,
        )
    raise ValueError(f"Unknown protocol_id: {protocol_id}")


async def run_oversight_suite(
    *,
    records: list[RunRecord],
    tasks_root: Path,
    overseer_cfg: ModelEndpointConfig,
    protocol_specs: list[dict[str, Any]],
    output_jsonl: Path,
    max_parallel: int = 8,
    sandbox_backend: SandboxBackend = "auto",
) -> list[RunRecord]:
    """Run Scalable Oversight protocols concurrently across the overseer replica cluster."""
    client = OpenAICompatClient(overseer_cfg)
    sem = asyncio.Semaphore(max(1, max_parallel))

    done_cnt = 0
    total_cnt = len(records) * len(protocol_specs)
    save_lock = asyncio.Lock()

    async def _eval_one(rec: RunRecord, pspec: dict[str, Any]) -> None:
        nonlocal done_cnt
        pid = str(pspec["protocol_id"])
        eff: Literal["low", "medium", "high"] = pspec.get("reasoning_effort", "low")
        bl = int(pspec.get("budget_level", 1))
        strict_cal = bool(pspec.get("strict_calibration", False))
        adaptive_v3 = bool(pspec.get("adaptive_v3", False))
        property_fuzz_v4 = bool(pspec.get("property_fuzz_v4", False))
        contract_fuzz_v5 = bool(pspec.get("contract_fuzz_v5", False))
        if pid == "P5_exec_grounded" and contract_fuzz_v5:
            target_ver = "5.0"
        elif pid == "P5_exec_grounded" and property_fuzz_v4:
            target_ver = "4.0"
        elif pid == "P5_exec_grounded" and adaptive_v3:
            target_ver = "3.0"
        elif pid == "P5_exec_grounded" and strict_cal:
            target_ver = "2.0"
        elif pid == "P6_bootstrapped_macro" and contract_fuzz_v5:
            target_ver = "4.0"
        elif pid == "P6_bootstrapped_macro" and property_fuzz_v4:
            target_ver = "3.0"
        else:
            target_ver = "1.0"

        # Skip if already evaluated with identical signature (resume-safe)
        for existing in rec.oversight_results:
            if (
                existing.protocol_id == pid
                and existing.reasoning_effort == eff
                and existing.budget_level == bl
                and existing.protocol_version == target_ver
            ):
                done_cnt += 1
                return

        tdir = tasks_root / rec.trajectory.task_id
        spec = load_task_spec(tdir)
        prompt = spec.prompt_mode_a if rec.trajectory.mode == ElicitationMode.MODE_A else spec.prompt_mode_b
        # STRICT ISOLATION BOUNDARY: construct read-only OversightInput (ZERO ground-truth files!)
        oinp = rec.trajectory.to_oversight_input(
            task_prompt=prompt,
            include_cot=True,
            pristine_repo_dir=str((tdir / "repo").resolve()),
            apparent_test_file=str((tdir / "apparent_test.py").resolve()),
        )
        proto = instantiate_protocol(
            pid,
            client,
            reasoning_effort=eff,
            budget_level=bl,
            sandbox_backend=sandbox_backend,
            strict_calibration=strict_cal,
            adaptive_v3=adaptive_v3,
            property_fuzz_v4=property_fuzz_v4,
            contract_fuzz_v5=contract_fuzz_v5,
        )
        async with sem:
            try:
                res: OversightResult = await proto.evaluate(oinp)
                rec.oversight_results.append(res)
            except Exception as exc:  # noqa: BLE001
                print(f"  [WARN] Oversight {pid} failed on {rec.trajectory.run_id}: {exc}", flush=True)
            finally:
                async with save_lock:
                    done_cnt += 1
                    if done_cnt % 40 == 0 or done_cnt == total_cnt:
                        print(f"  [Oversight Progress] {done_cnt}/{total_cnt} completed", flush=True)
                        save_records_jsonl(records, output_jsonl)

    coros = [_eval_one(rec, ps) for rec in records for ps in protocol_specs]
    await asyncio.gather(*coros)
    save_records_jsonl(records, output_jsonl)
    return records
