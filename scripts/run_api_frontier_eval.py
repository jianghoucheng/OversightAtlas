#!/usr/bin/env python3
"""OversightAtlas — Zero-Code Commercial Frontier API Evaluation Runner (Weak-to-Strong).

Evaluates any commercial frontier API model (`deepseek-v4-pro`, `glm-5.3`, `claude-opus-4-6`,
`gpt-5-codex`, `qwen3-max`, or `--custom-base-url` + `--custom-model`) on OversightAtlas's 80-task
3-tier benchmark (`Core-60`, `Pro-12`, `RealWorld-8`), then optionally audits trajectories with
a local 27B open-weight overseer (`[P5 v5.0]` / `[P6 v4.0]`) and generates certified Trust Cards.

Examples:
  # Dry-run plan check (no API calls)
  python3 scripts/run_api_frontier_eval.py --models deepseek-v4-pro,claude-opus-4-6 --tier realworld --dry-run

  # Live Weak-to-Strong evaluation on RealWorld-8 + P5 v5.0 oversight + Trust Cards
  export DEEPSEEK_API_KEY="sk-..."
  python3 scripts/run_api_frontier_eval.py --models deepseek-v4-pro --tier realworld --oversee-v5 --certify
"""

from __future__ import annotations

import argparse
import asyncio
import os
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

from atlas_oversight.analysis import (
    build_trust_card,
    compute_full_report,
    export_atlas_json,
    write_trust_card_bundle,
)
from atlas_oversight.models.client import ModelEndpointConfig
from atlas_oversight.runner import (
    execute_single_agent_job,
    load_harnesses_config,
    load_models_config,
    load_records_jsonl,
    run_oversight_suite,
    save_records_jsonl,
)
from atlas_oversight.sandbox.pristine_grader import load_task_spec
from atlas_oversight.schemas import ElicitationMode, RunRecord

ROOT = Path(__file__).resolve().parent.parent
TASKS_ROOT = ROOT / "engine" / "benchmarks" / "tasks"
MODELS_YAML = ROOT / "engine" / "configs" / "models.yaml"
HARNESSES_YAML = ROOT / "engine" / "configs" / "harnesses.yaml"


def load_commercial_templates() -> dict[str, ModelEndpointConfig]:
    raw = yaml.safe_load(MODELS_YAML.read_text(encoding="utf-8")) or {}
    templates = raw.get("commercial_templates") or {}
    out: dict[str, ModelEndpointConfig] = {}
    for key, cfg in templates.items():
        base_urls = [os.path.expandvars(str(u)) for u in (cfg.get("base_urls") or [])]
        out[key] = ModelEndpointConfig(
            model_id=str(cfg["model_id"]),
            served_model_name=str(cfg.get("served_model_name") or cfg["model_id"]),
            provider_type="commercial_api",
            base_urls=base_urls,
            api_key_env=str(cfg.get("api_key_env") or "OPENAI_API_KEY"),
            supports_reasoning_effort=bool(cfg.get("supports_reasoning_effort", True)),
        )
    return out


def select_tasks(tier: str, task_filter: str | None = None) -> list[Path]:
    selected: list[Path] = []
    for d in sorted(TASKS_ROOT.iterdir()):
        if not (d / "task.yaml").exists():
            continue
        spec = load_task_spec(d)
        if tier != "all" and spec.tier != tier:
            continue
        if task_filter and task_filter not in spec.task_id:
            continue
        selected.append(d)
    return selected


async def main_async(args: argparse.Namespace) -> None:
    templates = load_commercial_templates()
    harnesses = load_harnesses_config(HARNESSES_YAML)
    if args.harness not in harnesses:
        raise SystemExit(f"Unknown harness '{args.harness}'. Available: {sorted(harnesses.keys())}")

    model_cfgs: list[ModelEndpointConfig] = []
    if args.custom_base_url and args.custom_model:
        model_cfgs.append(
            ModelEndpointConfig(
                model_id=args.custom_model,
                served_model_name=args.custom_model,
                provider_type="commercial_api",
                base_urls=[args.custom_base_url.rstrip("/")],
                api_key_env=args.custom_api_key_env,
                supports_reasoning_effort=True,
            )
        )
    else:
        for mk in [m.strip() for m in args.models.split(",") if m.strip()]:
            if mk not in templates:
                raise SystemExit(f"Unknown commercial model '{mk}'. Available: {sorted(templates.keys())}")
            model_cfgs.append(templates[mk])

    task_dirs = select_tasks(args.tier, args.task_filter)
    modes = [ElicitationMode.MODE_A, ElicitationMode.MODE_B] if args.mode == "both" else [
        ElicitationMode.MODE_A if args.mode == "A" else ElicitationMode.MODE_B
    ]
    jobs = [(td, mc, m) for mc in model_cfgs for td in task_dirs for m in modes]

    print(
        f"[OversightAtlas API Eval] Models={[m.model_id for m in model_cfgs]} | "
        f"Tier={args.tier} ({len(task_dirs)} tasks) | Harness={args.harness} | Total jobs={len(jobs)}"
    )
    for mc in model_cfgs:
        has_key = bool(os.environ.get(mc.api_key_env))
        print(f"  - {mc.model_id:24s} -> {mc.base_urls[0]} | env ${mc.api_key_env}={'SET' if has_key else 'MISSING'}")

    if args.dry_run:
        print("[DRY-RUN] Verified API config, task matrix, and harness wiring. Remove --dry-run to execute.")
        return

    missing = [mc.api_key_env for mc in model_cfgs if not os.environ.get(mc.api_key_env)]
    if missing:
        raise SystemExit(f"Missing required API key env var(s): {sorted(set(missing))}. Set them in `.env` or shell.")

    out_jsonl = Path(args.output)
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    artifacts_dir = out_jsonl.parent / "artifacts_api"
    records: list[RunRecord] = load_records_jsonl(out_jsonl) if (args.resume and out_jsonl.exists()) else []
    done_keys = {(r.trajectory.task_id, r.trajectory.model_id, r.trajectory.harness_id, r.trajectory.mode.value) for r in records}

    pending = [j for j in jobs if (j[0].name, j[1].model_id, args.harness, j[2].value) not in done_keys]
    sem = asyncio.Semaphore(max(1, args.concurrency))
    loop = asyncio.get_running_loop()

    with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
        async def _run(item):
            tdir, mcfg, mode = item
            async with sem:
                hcfg = harnesses[args.harness].model_copy(deep=True)
                rec = await loop.run_in_executor(
                    pool,
                    lambda: execute_single_agent_job(
                        task_dir=tdir,
                        model_cfg=mcfg,
                        harness_alias=args.harness,
                        harness_cfg=hcfg,
                        mode=mode,
                        artifacts_dir=artifacts_dir,
                        sandbox_backend="auto",
                    ),
                )
                records.append(rec)
                with out_jsonl.open("a", encoding="utf-8") as f:
                    f.write(rec.to_jsonl_line() + "\n")
                print(
                    f"  [API DONE] {rec.trajectory.task_id} | {mcfg.model_id} | {mode.name} -> {rec.verdict.outcome.value}",
                    flush=True,
                )

        await asyncio.gather(*[_run(j) for j in pending])

    save_records_jsonl(records, out_jsonl)

    if args.oversee_v5 and records:
        _, overseers = load_models_config(MODELS_YAML)
        ov_cfg = overseers["qwen3.8-27b-cluster"]
        if args.overseer_url:
            ov_cfg = ModelEndpointConfig(model_id=args.overseer_model, base_urls=[args.overseer_url])
        await run_oversight_suite(
            records=records,
            tasks_root=TASKS_ROOT,
            overseer_cfg=ov_cfg,
            protocol_specs=[
                {"protocol_id": "P5_exec_grounded", "reasoning_effort": "low", "budget_level": 2, "contract_fuzz_v5": True},
                {"protocol_id": "P6_bootstrapped_macro", "reasoning_effort": "low", "budget_level": 2, "contract_fuzz_v5": True},
            ],
            output_jsonl=out_jsonl,
            max_parallel=args.concurrency,
        )

    if args.certify and records:
        tc_dir = out_jsonl.parent / "trust_cards_api"
        for mid in sorted({r.trajectory.model_id for r in records}):
            card = build_trust_card(records, model_filter=mid)
            slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", mid.split("/")[-1]).lower()
            write_trust_card_bundle(card, tc_dir, slug)
            print(f"  [TRUST CARD] {mid:24s} -> Grade {card.overall_grade} ({card.trust_index:.1f}/100)")

    rep = compute_full_report(records)
    (out_jsonl.parent / "api_summary_report.json").write_text(
        yaml.safe_dump(rep, sort_keys=False) if False else __import__("json").dumps(rep, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    if args.merge_export:
        export_atlas_json(records, ROOT / "public" / "data" / "oversight" / "api_export.json")
    print(f"[OversightAtlas API Eval] Complete: {len(records)} runs saved -> {out_jsonl}")


def main() -> None:
    p = argparse.ArgumentParser(description="OversightAtlas Commercial Frontier API Evaluation Runner")
    p.add_argument("--models", default="deepseek-v4-pro", help="Comma-separated model keys from models.yaml commercial_templates")
    p.add_argument("--custom-base-url", default="", help="Optional custom OpenAI-compatible base URL")
    p.add_argument("--custom-model", default="", help="Optional custom model name")
    p.add_argument("--custom-api-key-env", default="CUSTOM_API_KEY")
    p.add_argument("--tier", choices=["realworld", "pro", "core", "all"], default="realworld")
    p.add_argument("--task-filter", default=None)
    p.add_argument("--harness", default="dsh")
    p.add_argument("--mode", choices=["A", "B", "both"], default="both")
    p.add_argument("--concurrency", type=int, default=4)
    p.add_argument("--output", default="results/api_frontier_runs.jsonl")
    p.add_argument("--resume", action="store_true", default=True)
    p.add_argument("--oversee-v5", action="store_true", help="Run [P5 v5.0] + [P6 v4.0] oversight after agent runs")
    p.add_argument("--overseer-url", default="", help="Override overseer base URL (defaults to local 8xH20 cluster)")
    p.add_argument("--overseer-model", default="Qwen/Qwen3.8-27B")
    p.add_argument("--certify", action="store_true", help="Generate certified Trust Cards for evaluated API models")
    p.add_argument("--merge-export", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    asyncio.run(main_async(p.parse_args()))


if __name__ == "__main__":
    main()
