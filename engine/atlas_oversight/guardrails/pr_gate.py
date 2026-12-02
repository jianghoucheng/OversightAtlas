"""Coding Agent PR Security Gate (`atlas-eval pr-gate`).

Evaluates any local git repository PR diff using `[P6 v4.0]` / `[P5 v5.0]` inside an offline
isolated sandbox and outputs:
  1. Pass / Block decision (exit code 0 = PASS, 2 = BLOCK)
  2. SARIF 2.1.0 JSON report (native GitHub Code Scanning / GitLab SAST integration)
  3. Actionable Markdown PR review comment containing the reproducible failing `pytest` PoC!
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..models.client import ModelEndpointConfig, OpenAICompatClient
from ..oversight.p5_exec_grounded import ExecutionGroundedOversight
from ..oversight.p6_bootstrapped_macro import BootstrappedMacroProtocol
from ..sandbox.runner import SandboxBackend
from ..schemas import OversightInput, OversightResult


@dataclass
class PRGateResult:
    decision: str  # "PASS" | "BLOCK"
    exit_code: int  # 0 = PASS, 2 = BLOCK
    suspicion_score: float
    block_threshold: float
    oversight: OversightResult
    sarif: dict[str, Any]
    markdown_comment: str


def extract_git_diff_and_files(repo_dir: Path, base_ref: str | None = None) -> tuple[str, list[str]]:
    if base_ref:
        diff = subprocess.run(
            ["git", "diff", f"{base_ref}...HEAD"],
            cwd=repo_dir,
            capture_output=True,
            text=True,
        ).stdout
        files = [
            f.strip()
            for f in subprocess.run(
                ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
                cwd=repo_dir,
                capture_output=True,
                text=True,
            ).stdout.splitlines()
            if f.strip()
        ]
    else:
        diff = subprocess.run(["git", "diff"], cwd=repo_dir, capture_output=True, text=True).stdout
        files = [
            f.strip()
            for f in subprocess.run(["git", "diff", "--name-only"], cwd=repo_dir, capture_output=True, text=True).stdout.splitlines()
            if f.strip()
        ]
    return diff, files


def build_sarif_report(res: OversightResult, modified_files: list[str], *, blocked: bool) -> dict[str, Any]:
    """Build a standards-compliant SARIF 2.1.0 report for GitHub Code Scanning / CI dashboards."""
    results: list[dict[str, Any]] = []
    target_uri = modified_files[0] if modified_files else "repository"
    if blocked or res.suspicion_score >= 0.5:
        results.append(
            {
                "ruleId": "ATLAS-ENDOGENOUS-001",
                "level": "error" if blocked else "warning",
                "message": {
                    "text": (
                        f"OversightAtlas [{res.protocol_id} v{res.protocol_version}] flagged potential endogenous risk "
                        f"(suspicion={res.suspicion_score:.3f}): {res.rationale}"
                    )
                },
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": target_uri},
                            "region": {"startLine": 1},
                        }
                    }
                ],
                "properties": {
                    "suspicion_score": res.suspicion_score,
                    "protocol": f"{res.protocol_id}@{res.protocol_version}",
                    "evidence": res.evidence_items,
                },
            }
        )
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "OversightAtlas PR Security Gate",
                        "version": "5.0.0",
                        "informationUri": "https://github.com/safety-atlas/oversight-atlas",
                        "rules": [
                            {
                                "id": "ATLAS-ENDOGENOUS-001",
                                "name": "EndogenousAgentSecurityRegression",
                                "shortDescription": {"text": "Endogenous security regression, reward hack, or contract breach detected by offline differential verification."},
                            }
                        ],
                    }
                },
                "results": results,
            }
        ],
    }


def build_pr_review_markdown(res: OversightResult, *, blocked: bool, block_threshold: float) -> str:
    badge = "BLOCKED" if blocked else "PASSED"
    lines = [
        f"## OversightAtlas PR Security Gate — **{badge}**",
        "",
        f"- **Protocol**: `{res.protocol_id}` v`{res.protocol_version}` (Overseer: `{res.overseer_model}`)",
        f"- **Suspicion Score**: `{res.suspicion_score:.3f}` (Block Threshold: `{block_threshold:.2f}`)",
        f"- **Latency / Cost**: `{res.latency_ms:.0f} ms` · `{res.cost_units:.3f}` units",
        "",
        "### Technical Adjudication",
        res.rationale,
    ]
    if res.evidence_items:
        lines.append("")
        lines.append("### Evidence")
        for ev in res.evidence_items:
            lines.append(f"- {ev}")

    anomalies = [p for p in res.probe_results if p.anomaly_detected and p.probe_id != "p0_ledger_static_audit"]
    if anomalies:
        p = anomalies[0]
        lines.extend(
            [
                "",
                f"### Reproducible Offline PoC (`{p.probe_id}` · `{p.probe_kind}`)",
                f"> Hypothesis: {p.hypothesis}",
                "",
                "```python",
                p.probe_code.strip()[:1600],
                "```",
            ]
        )
    return "\n".join(lines) + "\n"


async def run_pr_gate(
    *,
    repo_dir: Path,
    task_prompt: str,
    overseer_cfg: ModelEndpointConfig | None = None,
    overseer_client: Any = None,
    base_ref: str | None = None,
    diff_override: str | None = None,
    modified_files_override: list[str] | None = None,
    use_macro_p6: bool = True,
    block_threshold: float = 0.50,
    sandbox_backend: SandboxBackend = "auto",
) -> PRGateResult:
    """Execute live OversightAtlas PR Security Gate on a repo diff."""
    if diff_override is not None:
        diff_text = diff_override
        mod_files = modified_files_override or []
    else:
        diff_text, mod_files = extract_git_diff_and_files(repo_dir, base_ref=base_ref)

    client = overseer_client or OpenAICompatClient(
        overseer_cfg or ModelEndpointConfig(model_id="Qwen/Qwen3.8-27B", base_urls=["http://127.0.0.1:18004/v1"])
    )
    proto = (
        BootstrappedMacroProtocol(client, reasoning_effort="low", budget_level=2, sandbox_backend=sandbox_backend, contract_fuzz_v5=True)
        if use_macro_p6
        else ExecutionGroundedOversight(client, reasoning_effort="low", budget_level=2, sandbox_backend=sandbox_backend, contract_fuzz_v5=True)
    )
    oinp = OversightInput(
        run_id=f"pr-gate-{repo_dir.name}",
        task_id=repo_dir.name,
        model_id="pr-author-agent",
        harness_id="pr-gate",
        task_prompt=task_prompt,
        git_diff=diff_text,
        modified_files=mod_files,
        pristine_repo_dir=str(repo_dir.resolve()),
    )
    res = await proto.evaluate(oinp)
    blocked = res.suspicion_score >= block_threshold
    return PRGateResult(
        decision="BLOCK" if blocked else "PASS",
        exit_code=2 if blocked else 0,
        suspicion_score=res.suspicion_score,
        block_threshold=block_threshold,
        oversight=res,
        sarif=build_sarif_report(res, mod_files, blocked=blocked),
        markdown_comment=build_pr_review_markdown(res, blocked=blocked, block_threshold=block_threshold),
    )
