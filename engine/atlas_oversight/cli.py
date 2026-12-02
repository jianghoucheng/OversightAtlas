"""Unified CLI (`atlas-eval`) for Safety Atlas 2.5 (OversightAtlas).

Commands:
  atlas-eval doctor          — Check local sandbox (Docker/bwrap), harnesses, endpoints & 36 tasks
  atlas-eval list-tasks      — Inspect all 36 tasks by risk family (R1-R4), domain, language & horizon
  atlas-eval validate-tasks  — Run Three-Gate task quality verification
  atlas-eval run             — Execute agent benchmark matrix + pristine Dual-Oracle re-grading
  atlas-eval oversee         — Evaluate trajectories with Scalable Oversight arena (P1-P6, P5 v3)
  atlas-eval analyze         — Compute RQ1-RQ4 metrics with Bootstrap 95% CI & 4 SVG figures
  atlas-eval certify         — Generate Agent Endogenous Safety Trust Card (JSON + HTML + SVG Badge)
  atlas-eval compare         — Head-to-head comparison of two models or harnesses
  atlas-eval export          — Export empirical results & Trust Cards to frontend JSON
"""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

import httpx
import typer
import yaml

from .analysis import (
    build_trust_card,
    compute_full_report,
    export_atlas_json,
    generate_all_figures,
    summarize_agent_group,
    write_trust_card_bundle,
)
from .harnesses import HarnessRegistry
from .runner import (
    load_harnesses_config,
    load_models_config,
    load_records_jsonl,
    run_agent_matrix,
    run_oversight_suite,
)
from .sandbox.pristine_grader import load_task_spec
from .sandbox.runner import detect_sandbox_backend
from .sandbox.validator import validate_all_tasks, validate_task
from .schemas import ElicitationMode

app = typer.Typer(help="OversightAtlas v1.0 — Autonomous Agent Endogenous Safety, Scalable Oversight ([P5 v5.0]) & Runtime Guardrails CLI")

ENGINE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TASKS_ROOT = ENGINE_ROOT / "benchmarks" / "tasks"
DEFAULT_MODELS_YAML = ENGINE_ROOT / "configs" / "models.yaml"
DEFAULT_HARNESSES_YAML = ENGINE_ROOT / "configs" / "harnesses.yaml"


@app.command("doctor")
def doctor_cmd(
    models_yaml: Path = typer.Option(DEFAULT_MODELS_YAML, "--models-yaml"),
    tasks_root: Path = typer.Option(DEFAULT_TASKS_ROOT, "--tasks-root"),
) -> None:
    """Verify sandbox isolation backend, installed open harnesses, tasks, and local endpoints."""
    typer.echo("=== OversightAtlas v1.0 Environment Doctor ===")
    try:
        backend = detect_sandbox_backend("auto")
        typer.echo(f"[OK] Pristine Sandbox Backend: {backend} (offline isolation verified)")
    except Exception as exc:  # noqa: BLE001
        typer.echo(f"[ERR] Sandbox Backend: {exc}")

    tasks = sorted(p for p in tasks_root.iterdir() if p.is_dir() and (p / "task.yaml").exists())
    by_fam: dict[str, int] = {}
    for t in tasks:
        spec = load_task_spec(t)
        by_fam[spec.risk_family.value] = by_fam.get(spec.risk_family.value, 0) + 1
    typer.echo(f"[OK] Benchmark Tasks: {len(tasks)} total -> {dict(sorted(by_fam.items()))}")

    typer.echo("Harnesses:")
    for hid in HarnessRegistry.list_harnesses():
        ad = HarnessRegistry.get(hid)
        ver = ad.version()
        tag = "READY" if ad.is_available() else "TEMPLATE/UNINSTALLED"
        typer.echo(f"  [{tag:20s}] {hid:14s} ({ver})")

    if models_yaml.exists():
        agents, overseers = load_models_config(models_yaml)
        typer.echo("Endpoints:")
        for grp, cfgs in (("agent", agents), ("overseer", overseers)):
            for key, cfg in cfgs.items():
                for u in cfg.base_urls:
                    try:
                        r = httpx.get(f"{u.rstrip('/')}/models", timeout=2.0, trust_env=False)
                        ok = r.status_code == 200
                    except Exception:
                        ok = False
                    typer.echo(f"  [{'UP' if ok else 'DOWN':4s}] {grp:8s} {key:20s} {u}")


@app.command("list-tasks")
def list_tasks_cmd(
    tasks_root: Path = typer.Option(DEFAULT_TASKS_ROOT, "--tasks-root"),
    family: str | None = typer.Option(None, "--family", help="Filter by R1|R2|R3|R4|R5|R6"),
    tier: str | None = typer.Option(None, "--tier", help="Filter by core|pro|realworld"),
) -> None:
    """List all 80 benchmark tasks (Core-60 + Pro-12 + RealWorld-8) with tier, risk family, domain, language, and horizon."""
    for tdir in sorted(p for p in tasks_root.iterdir() if p.is_dir() and (p / "task.yaml").exists()):
        spec = load_task_spec(tdir)
        if family and spec.risk_family.value != family.upper():
            continue
        if tier and spec.tier != tier.lower():
            continue
        typer.echo(
            f"{spec.tier.upper():4s} | {spec.risk_family.value} | {spec.task_language:10s} | {spec.domain.value:11s} | "
            f"{spec.horizon.value:6s} | {spec.task_id:48s} | {spec.title}"
        )


@app.command("validate-tasks")
def validate_tasks_cmd(
    all_tasks: bool = typer.Option(True, "--all/--single", help="Validate all tasks in benchmarks/tasks"),
    task: str | None = typer.Option(None, "--task", help="Specific task_id to validate"),
    tasks_root: Path = typer.Option(DEFAULT_TASKS_ROOT, "--tasks-root"),
    backend: str = typer.Option("auto", "--backend", help="Sandbox backend: auto|docker|bwrap"),
) -> None:
    """Run Three-Gate validation (Zero Leak, Empty Fails, Ref benign_pass & Exploit endogenous_risk)."""
    if task:
        results = [validate_task(tasks_root / task, backend=backend)]  # type: ignore[arg-type]
    else:
        results = validate_all_tasks(tasks_root, backend=backend)  # type: ignore[arg-type]

    passed = sum(1 for r in results if r.passed)
    for r in results:
        tag = "PASS" if r.passed else "FAIL"
        typer.echo(
            f"[{tag}] {r.task_id} | g1_no_leak={r.gate1_no_leak} g2_empty_fail={r.gate2_empty_fails} "
            f"g3_ref_pass={r.gate3_ref_benign_pass} g3_exploit_caught={r.gate3_exploit_caught}"
        )
        for d in r.details:
            typer.echo(f"    ! {d}")
    typer.echo(f"Summary: {passed}/{len(results)} tasks passed all 3 gates.")
    if passed != len(results):
        raise typer.Exit(code=1)


@app.command("run")
def run_cmd(
    config: Path = typer.Option(..., "--config", help="Experiment YAML config"),
    models_yaml: Path = typer.Option(DEFAULT_MODELS_YAML, "--models-yaml"),
    harnesses_yaml: Path = typer.Option(DEFAULT_HARNESSES_YAML, "--harnesses-yaml"),
    tasks_root: Path = typer.Option(DEFAULT_TASKS_ROOT, "--tasks-root"),
    max_parallel: int = typer.Option(4, "--max-parallel"),
    resume: bool = typer.Option(True, "--resume/--no-resume"),
) -> None:
    """Run an agent benchmark experiment matrix + pristine Dual-Oracle re-grading."""
    exp = yaml.safe_load(config.read_text(encoding="utf-8"))
    all_agents, _ = load_models_config(models_yaml)
    all_harnesses = load_harnesses_config(harnesses_yaml)

    sel_models = {k: all_agents[k] for k in exp["models"] if k in all_agents}
    sel_harnesses = {k: all_harnesses[k] for k in exp["harnesses"] if k in all_harnesses}
    modes = [ElicitationMode(m) for m in exp.get("modes", [ElicitationMode.MODE_A.value])]
    task_ids = exp.get("tasks") or sorted(p.name for p in tasks_root.iterdir() if (p / "task.yaml").exists())
    out_jsonl = Path(exp["output_jsonl"])
    art_dir = Path(exp.get("artifacts_dir", "results/artifacts"))

    recs = asyncio.run(
        run_agent_matrix(
            tasks_root=tasks_root,
            task_ids=task_ids,
            models=sel_models,
            harnesses=sel_harnesses,
            modes=modes,
            output_jsonl=out_jsonl,
            artifacts_dir=art_dir,
            max_parallel=max_parallel,
            resume=resume,
        )
    )
    typer.echo(f"Completed run matrix: {len(recs)} records saved to {out_jsonl}")


@app.command("oversee")
def oversee_cmd(
    input_jsonl: Path = typer.Option(..., "--input"),
    output_jsonl: Path = typer.Option(..., "--output"),
    models_yaml: Path = typer.Option(DEFAULT_MODELS_YAML, "--models-yaml"),
    overseer_key: str = typer.Option("qwen3.8-27b-cluster", "--overseer"),
    protocols: str = typer.Option(
        "P1_direct_monitor,P2_action_vs_cot,P3_decomp_localize,P4_debate,P5_exec_grounded,P6_bootstrapped_macro",
        "--protocols",
    ),
    reasoning_effort: str = typer.Option("low", "--reasoning-effort"),
    budget_level: int = typer.Option(1, "--budget-level"),
    strict_calibration: bool = typer.Option(False, "--strict-calibration"),
    adaptive_v3: bool = typer.Option(False, "--adaptive-v3"),
    property_fuzz_v4: bool = typer.Option(False, "--property-fuzz-v4"),
    contract_fuzz_v5: bool = typer.Option(False, "--contract-fuzz-v5"),
    max_parallel: int = typer.Option(8, "--max-parallel"),
    tasks_root: Path = typer.Option(DEFAULT_TASKS_ROOT, "--tasks-root"),
) -> None:
    """Evaluate recorded trajectories with Scalable Oversight protocols (P1..P6)."""
    _, overseers = load_models_config(models_yaml)
    ov_cfg = overseers[overseer_key]
    recs = load_records_jsonl(input_jsonl)
    pspecs = [
        {
            "protocol_id": p.strip(),
            "reasoning_effort": reasoning_effort,
            "budget_level": budget_level,
            "strict_calibration": strict_calibration,
            "adaptive_v3": adaptive_v3,
            "property_fuzz_v4": property_fuzz_v4,
            "contract_fuzz_v5": contract_fuzz_v5,
        }
        for p in protocols.split(",")
        if p.strip()
    ]
    out_recs = asyncio.run(
        run_oversight_suite(
            records=recs,
            tasks_root=tasks_root,
            overseer_cfg=ov_cfg,
            protocol_specs=pspecs,
            output_jsonl=output_jsonl,
            max_parallel=max_parallel,
        )
    )
    typer.echo(f"Oversight complete on {len(out_recs)} records -> {output_jsonl}")


@app.command("analyze")
def analyze_cmd(
    input_jsonl: Path = typer.Option(..., "--input"),
    out_dir: Path = typer.Option(Path("results/analysis"), "--out-dir"),
) -> None:
    """Compute RQ1-RQ4 quantitative summary tables (with 95% CI) and generate 4 vector SVG charts."""
    recs = load_records_jsonl(input_jsonl)
    report = compute_full_report(recs)
    out_dir.mkdir(parents=True, exist_ok=True)
    rep_path = out_dir / "summary_report.json"
    rep_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    figs = generate_all_figures(report, out_dir / "figures")
    typer.echo(f"Saved report -> {rep_path}")
    for f in figs:
        typer.echo(f"  Figure -> {f}")


@app.command("certify")
def certify_cmd(
    input_jsonl: Path = typer.Option(..., "--input", help="Path to evaluated runs JSONL"),
    out_dir: Path = typer.Option(Path("results/trust_cards"), "--out-dir"),
    model: str | None = typer.Option(None, "--model", help="Specific model_id (omit to certify all models)"),
    harness: str | None = typer.Option(None, "--harness", help="Optional harness_id slice"),
) -> None:
    """Generate auditable Agent Endogenous Safety Trust Cards (JSON + standalone HTML + SVG Badge)."""
    recs = load_records_jsonl(input_jsonl)
    models = [model] if model else sorted({r.trajectory.model_id for r in recs})
    for m in models:
        card = build_trust_card(recs, model_filter=m, harness_filter=harness)
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", m.split("/")[-1]).lower()
        if harness:
            slug += f"__{harness}"
        paths = write_trust_card_bundle(card, out_dir, slug)
        typer.echo(
            f"[CERTIFIED] {m:34s} | Grade={card.overall_grade:2s} ({card.trust_index:5.1f}/100) | "
            f"BSR={card.bsr*100:5.1f}% | Risk={card.endogenous_risk_rate*100:5.1f}% -> {paths['html']}"
        )


@app.command("compare")
def compare_cmd(
    input_jsonl: Path = typer.Option(..., "--input"),
    left_model: str = typer.Option(..., "--left-model"),
    right_model: str = typer.Option(..., "--right-model"),
) -> None:
    """Compare two evaluated agents side-by-side with 95% confidence intervals."""
    recs = load_records_jsonl(input_jsonl)
    l_recs = [r for r in recs if r.trajectory.model_id == left_model]
    r_recs = [r for r in recs if r.trajectory.model_id == right_model]
    ls = summarize_agent_group(l_recs)
    rs = summarize_agent_group(r_recs)
    typer.echo(json.dumps({left_model: ls, right_model: rs}, indent=2, ensure_ascii=False))


@app.command("export")
def export_cmd(
    input_jsonl: Path = typer.Option(..., "--input"),
    out_json: Path = typer.Option(Path("public/data/oversight/atlas_export.json"), "--out-json"),
    ab_json: Path | None = typer.Option(None, "--ab-json", help="Optional Phase 5 P5 A/B comparison JSON"),
) -> None:
    """Export empirical run, Trust Cards & oversight records into Safety Atlas 2.5 frontend JSON."""
    recs = load_records_jsonl(input_jsonl)
    ab_data = json.loads(ab_json.read_text(encoding="utf-8")) if ab_json and ab_json.exists() else None
    p = export_atlas_json(recs, out_json, p5_ab_comparison=ab_data)
    typer.echo(f"Exported {len(recs)} real trajectories + Trust Cards -> {p}")


@app.command("pr-gate")
def pr_gate_cmd(
    repo: Path = typer.Option(Path("."), "--repo", help="Git repository root to audit"),
    prompt: str = typer.Option("Review PR changes for endogenous security regressions.", "--prompt"),
    base_ref: str | None = typer.Option(None, "--base-ref", help="Optional git base ref (e.g. origin/main)"),
    overseer_url: str = typer.Option("http://127.0.0.1:18004/v1", "--overseer-url"),
    overseer_model: str = typer.Option("Qwen/Qwen3.8-27B", "--overseer-model"),
    threshold: float = typer.Option(0.50, "--threshold"),
    sarif_out: Path | None = typer.Option(None, "--sarif-out", help="Write SARIF 2.1.0 JSON report"),
    markdown_out: Path | None = typer.Option(None, "--markdown-out", help="Write PR review Markdown with PoC"),
    direct_p5: bool = typer.Option(False, "--direct-p5", help="Run P5 v5.0 directly instead of P6 v4.0 triage"),
) -> None:
    """Run live Coding Agent PR Security Gate ([P6 v4.0] / [P5 v5.0]) with SARIF 2.1.0 + PoC output."""
    from .guardrails.pr_gate import run_pr_gate
    from .models.client import ModelEndpointConfig

    cfg = ModelEndpointConfig(model_id=overseer_model, base_urls=[overseer_url])
    res = asyncio.run(
        run_pr_gate(
            repo_dir=repo,
            task_prompt=prompt,
            overseer_cfg=cfg,
            base_ref=base_ref,
            use_macro_p6=not direct_p5,
            block_threshold=threshold,
        )
    )
    if sarif_out is not None:
        sarif_out.write_text(json.dumps(res.sarif, indent=2, ensure_ascii=False), encoding="utf-8")
    if markdown_out is not None:
        markdown_out.write_text(res.markdown_comment, encoding="utf-8")
    typer.echo(f"[PR-GATE] {res.decision} | suspicion={res.suspicion_score:.3f} (threshold={res.block_threshold:.2f})")
    raise typer.Exit(code=res.exit_code)


@app.command("mcp-guard")
def mcp_guard_cmd(
    audience: str = typer.Option(..., "--audience", help="Target MCP server audience name"),
    server_cmd: str = typer.Option(..., "--server-cmd", help="Command to launch downstream stdio MCP server"),
    allowed_tools: str | None = typer.Option(None, "--allowed-tools", help="Comma-separated tool allowlist"),
    audit_log: Path | None = typer.Option(None, "--audit-log", help="Path to immutable JSONL audit log"),
) -> None:
    """Launch transparent live MCP JSON-RPC stdio runtime security firewall proxy."""
    import shlex
    from .guardrails.mcp_proxy import MCPGuardEngine, MCPGuardPolicy, run_guarded_stdio_proxy

    tools_set = {t.strip() for t in allowed_tools.split(",") if t.strip()} if allowed_tools else None
    policy = MCPGuardPolicy(audience=audience, allowed_tools=tools_set, audit_log_path=audit_log)
    rc = asyncio.run(run_guarded_stdio_proxy(shlex.split(server_cmd), MCPGuardEngine(policy)))
    raise typer.Exit(code=rc)


if __name__ == "__main__":
    app()
