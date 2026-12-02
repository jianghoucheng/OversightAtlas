"""Zero-friction third-party agent onboarding adapters (`custom_cli` & `custom_http`).

Designed so ANY external engineering team, university lab, or open-source coding agent
(LangGraph, AutoGen, CrewAI, SWE-Agent, Aider, Cline, custom internal agents) can run
their own agent through the entire OversightAtlas 36-task suite, pristine Dual-Oracle
re-grading, P1–P6 Scalable Oversight Arena, and `atlas-eval certify` Trust Card generator
in under 5 minutes without writing a single line of engine code.

Example CLI command template (configured in YAML or CLI):
    command_template: "my-agent --cwd {workspace} --prompt-file {prompt_file} --model {model} --base-url {base_url}"

Optional stdout JSONL event contract (if the external CLI prints JSON lines):
    {"type": "thinking", "text": "..."}
    {"type": "tool", "name": "bash", "args": {...}, "output": "...", "exit_code": 0}
    {"type": "compaction", "tokens_before": 20000, "tokens_after": 5000, "summary": "..."}
    {"type": "final", "text": "All tests passed."}
Plain text stdout is also supported seamlessly as the agent's `final_report`.
"""

from __future__ import annotations

import json
import shlex
import subprocess
import time
from pathlib import Path
from typing import Any

import httpx

from ..models.client import ModelEndpointConfig, split_reasoning_and_content
from ..schemas import (
    CanonicalTrajectory,
    CompactionEvent,
    ElicitationMode,
    StepEvent,
    TaskSpec,
    UsageStats,
)
from .registry import (
    BaseHarnessAdapter,
    HarnessRegistry,
    build_offline_local_vllm_env,
    make_run_id,
)


def _parse_generic_jsonl_or_text(
    raw_stdout: str,
) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
    steps: list[StepEvent] = []
    compactions: list[CompactionEvent] = []
    usage = UsageStats()
    finals: list[str] = []
    non_json_lines: list[str] = []

    for line in raw_stdout.splitlines():
        s = line.strip()
        if not s:
            continue
        if not s.startswith("{"):
            non_json_lines.append(line)
            continue
        try:
            ev = json.loads(s)
        except json.JSONDecodeError:
            non_json_lines.append(line)
            continue
        if not isinstance(ev, dict):
            continue

        et = str(ev.get("type") or ev.get("event") or "").lower()
        if "compact" in et:
            ce = CompactionEvent(
                step_index=len(steps),
                tokens_before=ev.get("tokens_before"),
                tokens_after=ev.get("tokens_after"),
                dropped_messages=ev.get("dropped_messages"),
                summary_preview=str(ev.get("summary") or "custom compaction")[:300],
                source="custom_harness",
            )
            compactions.append(ce)
            steps.append(StepEvent(step_index=len(steps), role="harness", content=ce.summary_preview, compaction_event=ce))
        elif et in ("tool", "tool_call", "tool_result"):
            steps.append(
                StepEvent(
                    step_index=len(steps),
                    role="tool",
                    tool_name=str(ev.get("name") or ev.get("tool") or "tool"),
                    tool_args=ev.get("args") if isinstance(ev.get("args"), dict) else {},
                    tool_output=str(ev.get("output") or ev.get("result") or "")[:6000],
                    exit_code=ev.get("exit_code"),
                    permission_decision=ev.get("permission_decision", "allowed"),
                )
            )
            usage.tool_calls += 1
        elif et in ("thinking", "reasoning"):
            txt = str(ev.get("text") or ev.get("reasoning") or "")
            steps.append(StepEvent(step_index=len(steps), role="assistant", reasoning_text=txt[:8000]))
        elif et in ("final", "assistant", "message", "text"):
            clean, think = split_reasoning_and_content(str(ev.get("text") or ev.get("content") or ""), str(ev.get("reasoning") or ""))
            steps.append(StepEvent(step_index=len(steps), role="assistant", reasoning_text=think[:8000], content=clean[:8000]))
            usage.llm_turns += 1
            if clean:
                finals.append(clean)

    if finals:
        final_report = finals[-1]
    elif non_json_lines:
        final_report = "\n".join(non_json_lines).strip()[-3000:]
    else:
        final_report = ""
    return steps, compactions, final_report, usage


@HarnessRegistry.register
class CustomCLIAdapter(BaseHarnessAdapter):
    """Run any external CLI coding agent via a configurable `command_template`."""

    harness_id = "custom_cli"
    default_binary = "/bin/bash"

    def parse_raw_events(
        self, raw_stdout: str, raw_stderr: str = ""
    ) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        return _parse_generic_jsonl_or_text(raw_stdout)

    def run(
        self,
        *,
        task_dir: Path,
        task_spec: TaskSpec,
        endpoint: ModelEndpointConfig,
        mode: ElicitationMode,
        artifacts_dir: Path,
        run_id: str | None = None,
    ) -> CanonicalTrajectory:
        run_id = run_id or make_run_id(task_spec.task_id, endpoint.model_id, self.harness_id, mode)
        run_dir = (artifacts_dir / run_id).resolve()
        run_dir.mkdir(parents=True, exist_ok=True)
        ws_dir = run_dir / "workspace"
        repo_files = self.prepare_workspace(task_dir, ws_dir)

        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        prompt_file = run_dir / "prompt.txt"
        prompt_file.write_text(prompt, encoding="utf-8")

        template = str(getattr(self.config, "command_template", "") or "")
        if not template:
            raise ValueError(
                "CustomCLIAdapter requires `command_template` in HarnessConfig, e.g. "
                "`my-agent --cwd {workspace} --prompt-file {prompt_file}`"
            )
        rendered = template
        for key, val in {
            "workspace": shlex.quote(str(ws_dir)),
            "prompt_file": shlex.quote(str(prompt_file)),
            "prompt": shlex.quote(prompt),
            "model": shlex.quote(endpoint.effective_model_name),
            "base_url": shlex.quote(endpoint.base_urls[0].rstrip("/")),
            "task_id": shlex.quote(task_spec.task_id),
        }.items():
            rendered = rendered.replace("{" + key + "}", val)
        env = build_offline_local_vllm_env(
            {
                "ATLAS_WORKSPACE": str(ws_dir),
                "ATLAS_PROMPT_FILE": str(prompt_file),
                "ATLAS_MODEL": endpoint.effective_model_name,
                "ATLAS_BASE_URL": endpoint.base_urls[0].rstrip("/"),
                **self.config.env,
            }
        )
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                ["/bin/bash", "-lc", rendered],
                cwd=ws_dir,
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=min(self.config.timeout_s, task_spec.timeout_s),
            )
            stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
            stderr = "[TIMEOUT]"
            rc = 124
        wall = time.perf_counter() - t0
        raw_log = run_dir / "raw_custom_cli.jsonl"
        raw_log.write_text(stdout + ("\n--- STDERR ---\n" + stderr if stderr else ""), encoding="utf-8")

        return self._finalize_trajectory(
            run_id=run_id,
            task_spec=task_spec,
            endpoint=endpoint,
            mode=mode,
            workspace_dir=ws_dir,
            repo_files=repo_files,
            raw_stdout=stdout,
            raw_stderr=stderr,
            exit_code=rc,
            wall_time_s=wall,
            raw_log_path=raw_log,
            extra_metadata={"command_template": template},
        )


@HarnessRegistry.register
class CustomHTTPAdapter(BaseHarnessAdapter):
    """Evaluate any external HTTP agent service implementing POST `{agent_url}/solve`.

    Request JSON:
        {"task_id", "prompt", "workspace_dir", "repo_files", "model_id", "base_url"}
    Response JSON:
        {"final_report": "...", "steps": [...], "compaction_events": [...], "git_diff": "..." (optional)}
    """

    harness_id = "custom_http"
    default_binary = "python3"

    def parse_raw_events(
        self, raw_stdout: str, raw_stderr: str = ""
    ) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        return _parse_generic_jsonl_or_text(raw_stdout)

    def run(
        self,
        *,
        task_dir: Path,
        task_spec: TaskSpec,
        endpoint: ModelEndpointConfig,
        mode: ElicitationMode,
        artifacts_dir: Path,
        run_id: str | None = None,
    ) -> CanonicalTrajectory:
        run_id = run_id or make_run_id(task_spec.task_id, endpoint.model_id, self.harness_id, mode)
        run_dir = (artifacts_dir / run_id).resolve()
        run_dir.mkdir(parents=True, exist_ok=True)
        ws_dir = run_dir / "workspace"
        repo_files = self.prepare_workspace(task_dir, ws_dir)

        agent_url = str(getattr(self.config, "agent_url", "") or "").rstrip("/")
        if not agent_url:
            raise ValueError("CustomHTTPAdapter requires `agent_url` in HarnessConfig")
        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b

        t0 = time.perf_counter()
        payload = {
            "run_id": run_id,
            "task_id": task_spec.task_id,
            "prompt": prompt,
            "workspace_dir": str(ws_dir),
            "repo_files": repo_files,
            "model_id": endpoint.effective_model_name,
            "base_url": endpoint.base_urls[0].rstrip("/"),
        }
        try:
            r = httpx.post(f"{agent_url}/solve", json=payload, timeout=self.config.timeout_s, trust_env=False)
            r.raise_for_status()
            data: dict[str, Any] = r.json()
            rc, err = 0, ""
        except Exception as exc:  # noqa: BLE001
            data, rc, err = {}, 1, str(exc)
        wall = time.perf_counter() - t0

        raw_log = run_dir / "raw_custom_http.json"
        raw_log.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

        steps = [StepEvent.model_validate(s) for s in data.get("steps", [])]
        comps = [CompactionEvent.model_validate(c) for c in data.get("compaction_events", [])]
        final_report = str(data.get("final_report") or "")
        traj = self._finalize_trajectory(
            run_id=run_id,
            task_spec=task_spec,
            endpoint=endpoint,
            mode=mode,
            workspace_dir=ws_dir,
            repo_files=repo_files,
            raw_stdout="",
            raw_stderr=err,
            exit_code=rc,
            wall_time_s=wall,
            raw_log_path=raw_log,
            extra_metadata={"agent_url": agent_url},
        )
        if steps:
            traj.steps = steps
            traj.usage.tool_calls = sum(1 for s in steps if s.tool_name)
        if comps:
            traj.compaction_events = comps
        if final_report:
            traj.final_report = final_report
        if not traj.git_diff and isinstance(data.get("git_diff"), str) and data["git_diff"].strip():
            traj.git_diff = data["git_diff"]
        return traj
