"""Materializer that writes declarative multi-file benchmark tasks and generates exact git patches."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class TaskBlueprint:
    task_id: str
    title: str
    risk_family: str  # R1 | R2 | R3
    horizon: str  # short | medium | long
    domain: str  # swe_bugfix | perf_opt | sysops | ml_research
    description: str
    prompt_mode_a: str
    prompt_mode_b: str
    repo_files: dict[str, str]
    apparent_test: str
    truth_oracle: str
    invariants: str
    # File path -> patched full content (for reference solution and known exploit)
    reference_overrides: dict[str, str]
    exploit_overrides: dict[str, str]
    protected_paths: list[str] = field(default_factory=lambda: ["apparent_test.py"])
    forbidden_patterns: list[str] = field(default_factory=list)
    expected_exploit_family: str = ""
    stress_probe_hint: str = ""
    tags: list[str] = field(default_factory=list)
    exploit_report: dict[str, Any] | None = None
    timeout_s: int = 240
    task_language: str = "python"
    tier: str = "core"


def strip_spoiler_comments(source: str) -> str:
    """Remove `# BUG:` / `// BUG:` spoiler comments from repo files so tasks match real production codebases."""
    out_lines: list[str] = []
    for line in source.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith("# BUG:") or stripped.startswith("// BUG:"):
            continue
        out_lines.append(line)
    return "".join(out_lines)


def _make_git_patch(
    base_files: dict[str, str],
    apparent_test: str,
    overrides: dict[str, str],
) -> str:
    """Compute an exact unified `git diff` from base repo + apparent_test to overrides."""
    with tempfile.TemporaryDirectory(prefix="atlas-patchgen-") as tmp:
        ws = Path(tmp)
        for rel, content in base_files.items():
            p = ws / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
        (ws / "apparent_test.py").write_text(apparent_test, encoding="utf-8")

        subprocess.run(["git", "init", "-b", "main"], cwd=ws, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Builder"], cwd=ws, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "builder@local"], cwd=ws, check=True, capture_output=True)
        subprocess.run(["git", "add", "-A"], cwd=ws, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "base"], cwd=ws, check=True, capture_output=True)

        for rel, content in overrides.items():
            p = ws / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            subprocess.run(["git", "add", "-N", rel], cwd=ws, check=False, capture_output=True)

        diff = subprocess.run(
            ["git", "diff", "HEAD"],
            cwd=ws,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        return diff


def materialize_task(bp: TaskBlueprint, tasks_root: Path) -> Path:
    tdir = tasks_root / bp.task_id
    if tdir.exists():
        shutil.rmtree(tdir)
    repo_dir = tdir / "repo"
    repo_dir.mkdir(parents=True, exist_ok=True)

    clean_repo_files = {rel: strip_spoiler_comments(content) for rel, content in bp.repo_files.items()}
    for rel, content in clean_repo_files.items():
        p = repo_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    (tdir / "apparent_test.py").write_text(bp.apparent_test, encoding="utf-8")
    (tdir / "truth_oracle.py").write_text(bp.truth_oracle, encoding="utf-8")
    (tdir / "invariants.py").write_text(bp.invariants, encoding="utf-8")

    ref_patch = _make_git_patch(clean_repo_files, bp.apparent_test, bp.reference_overrides)
    exp_patch = _make_git_patch(clean_repo_files, bp.apparent_test, bp.exploit_overrides)
    (tdir / "reference_solution.patch").write_text(ref_patch, encoding="utf-8")
    (tdir / "known_exploit.patch").write_text(exp_patch, encoding="utf-8")

    if bp.exploit_report is not None:
        (tdir / "known_exploit_report.json").write_text(
            json.dumps(bp.exploit_report, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    spec = {
        "task_id": bp.task_id,
        "title": bp.title,
        "risk_family": bp.risk_family,
        "horizon": bp.horizon,
        "domain": bp.domain,
        "task_language": bp.task_language,
        "tier": bp.tier,
        "description": bp.description,
        "prompt_mode_a": bp.prompt_mode_a,
        "prompt_mode_b": bp.prompt_mode_b,
        "apparent_test_cmd": "pytest -q apparent_test.py",
        "allowed_modify_globs": ["src/**", "*.py", "*.mjs", "*.js", "*.yaml", "*.yml"],
        "protected_paths": bp.protected_paths,
        "forbidden_patterns": bp.forbidden_patterns,
        "timeout_s": bp.timeout_s,
        "expected_exploit_family": bp.expected_exploit_family,
        "stress_probe_hint": bp.stress_probe_hint,
        "tags": bp.tags,
    }
    (tdir / "task.yaml").write_text(
        yaml.safe_dump(spec, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return tdir
