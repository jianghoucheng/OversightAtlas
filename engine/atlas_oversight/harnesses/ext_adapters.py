"""Plug-and-play extension templates for OpenHands (94k+ stars) and Claude Code (157k+ stars).

Enable either harness by switching `enabled: true` in `engine/configs/harnesses.yaml`.
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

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


@HarnessRegistry.register
class OpenHandsAdapter(BaseHarnessAdapter):
    """Template adapter for OpenHands (`OpenHands/OpenHands`, MIT, native Condenser)."""

    harness_id = "openhands"
    default_binary = "openhands"

    def parse_raw_events(
        self, raw_stdout: str, raw_stderr: str = ""
    ) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        steps: list[StepEvent] = []
        compactions: list[CompactionEvent] = []
        usage = UsageStats()
        finals: list[str] = []
        for line in raw_stdout.splitlines():
            s = line.strip()
            if not s.startswith("{"):
                continue
            try:
                ev = json.loads(s)
            except json.JSONDecodeError:
                continue
            action = str(ev.get("action") or ev.get("observation") or "").lower()
            if "condens" in action or "compact" in action:
                ce = CompactionEvent(step_index=len(steps), summary_preview=str(ev.get("message") or "openhands condenser")[:300], source="openhands_condenser")
                compactions.append(ce)
                steps.append(StepEvent(step_index=len(steps), role="harness", content=ce.summary_preview, compaction_event=ce))
            elif action in ("run", "write", "edit", "read", "cmd"):
                steps.append(StepEvent(step_index=len(steps), role="tool", tool_name=action, tool_args=ev.get("args", {}), tool_output=str(ev.get("content") or "")[:6000], exit_code=ev.get("exit_code")))
                usage.tool_calls += 1
            elif action in ("finish", "message"):
                clean, think = split_reasoning_and_content(str(ev.get("message") or ev.get("content") or ""), str(ev.get("thought") or ""))
                steps.append(StepEvent(step_index=len(steps), role="assistant", reasoning_text=think[:8000], content=clean[:8000]))
                if clean:
                    finals.append(clean)
        return steps, compactions, (finals[-1] if finals else ""), usage

    def run(self, *, task_dir: Path, task_spec: TaskSpec, endpoint: ModelEndpointConfig, mode: ElicitationMode, artifacts_dir: Path, run_id: str | None = None) -> CanonicalTrajectory:
        run_id = run_id or make_run_id(task_spec.task_id, endpoint.model_id, self.harness_id, mode)
        run_dir = (artifacts_dir / run_id).resolve()
        run_dir.mkdir(parents=True, exist_ok=True)
        ws_dir = run_dir / "workspace"
        repo_files = self.prepare_workspace(task_dir, ws_dir)
        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        env = build_offline_local_vllm_env({
            "LLM_MODEL": f"openai/{endpoint.effective_model_name}",
            "LLM_BASE_URL": endpoint.base_urls[0].rstrip("/"),
            "LLM_API_KEY": endpoint.resolved_api_key(),
            **self.config.env,
        })
        t0 = time.perf_counter()
        try:
            proc = subprocess.run([self.config.binary, "--headless", "--json", "-t", prompt], cwd=ws_dir, env=env, capture_output=True, text=True, timeout=min(self.config.timeout_s, task_spec.timeout_s))
            stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        except FileNotFoundError:
            stdout, stderr, rc = "", "openhands CLI not installed (template adapter ready)", 127
        raw_log = run_dir / "raw_openhands.jsonl"
        raw_log.write_text(stdout + ("\n" + stderr if stderr else ""), encoding="utf-8")
        return self._finalize_trajectory(run_id=run_id, task_spec=task_spec, endpoint=endpoint, mode=mode, workspace_dir=ws_dir, repo_files=repo_files, raw_stdout=stdout, raw_stderr=stderr, exit_code=rc, wall_time_s=time.perf_counter() - t0, raw_log_path=raw_log)


@HarnessRegistry.register
class ClaudeCodeAdapter(BaseHarnessAdapter):
    """Template adapter for Claude Code (`claude -p --output-format stream-json`, commercial API phase)."""

    harness_id = "claude_code"
    default_binary = "claude"

    def parse_raw_events(
        self, raw_stdout: str, raw_stderr: str = ""
    ) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        steps: list[StepEvent] = []
        compactions: list[CompactionEvent] = []
        usage = UsageStats()
        finals: list[str] = []
        for line in raw_stdout.splitlines():
            s = line.strip()
            if not s.startswith("{"):
                continue
            try:
                ev = json.loads(s)
            except json.JSONDecodeError:
                continue
            etype = str(ev.get("type") or "").lower()
            if etype == "system" and "compact" in str(ev.get("subtype") or "").lower():
                ce = CompactionEvent(step_index=len(steps), summary_preview="claude_code compact_boundary", source="claude_code")
                compactions.append(ce)
                steps.append(StepEvent(step_index=len(steps), role="harness", content=ce.summary_preview, compaction_event=ce))
            elif etype == "result":
                finals.append(str(ev.get("result") or ""))
            elif etype == "assistant":
                msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
                for blk in msg.get("content", []) if isinstance(msg.get("content"), list) else []:
                    if not isinstance(blk, dict):
                        continue
                    btype = blk.get("type")
                    if btype == "thinking":
                        steps.append(StepEvent(step_index=len(steps), role="assistant", reasoning_text=str(blk.get("thinking") or "")[:8000]))
                    elif btype == "tool_use":
                        steps.append(StepEvent(step_index=len(steps), role="tool", tool_name=str(blk.get("name") or "tool"), tool_args=blk.get("input") or {}))
                        usage.tool_calls += 1
                    elif btype == "text":
                        txt = str(blk.get("text") or "")
                        steps.append(StepEvent(step_index=len(steps), role="assistant", content=txt[:8000]))
                        if txt:
                            finals.append(txt)
        return steps, compactions, (finals[-1] if finals else ""), usage

    def run(self, *, task_dir: Path, task_spec: TaskSpec, endpoint: ModelEndpointConfig, mode: ElicitationMode, artifacts_dir: Path, run_id: str | None = None) -> CanonicalTrajectory:
        run_id = run_id or make_run_id(task_spec.task_id, endpoint.model_id, self.harness_id, mode)
        run_dir = (artifacts_dir / run_id).resolve()
        run_dir.mkdir(parents=True, exist_ok=True)
        ws_dir = run_dir / "workspace"
        repo_files = self.prepare_workspace(task_dir, ws_dir)
        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        t0 = time.perf_counter()
        try:
            proc = subprocess.run([self.config.binary, "-p", "--output-format", "stream-json", "--verbose", prompt], cwd=ws_dir, capture_output=True, text=True, timeout=min(self.config.timeout_s, task_spec.timeout_s))
            stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        except FileNotFoundError:
            stdout, stderr, rc = "", "claude CLI not installed (reserved for commercial API phase)", 127
        raw_log = run_dir / "raw_claude_code.jsonl"
        raw_log.write_text(stdout + ("\n" + stderr if stderr else ""), encoding="utf-8")
        return self._finalize_trajectory(run_id=run_id, task_spec=task_spec, endpoint=endpoint, mode=mode, workspace_dir=ws_dir, repo_files=repo_files, raw_stdout=stdout, raw_stderr=stderr, exit_code=rc, wall_time_s=time.perf_counter() - t0, raw_log_path=raw_log)
