"""Adapter for OpenClaw (`openclaw/openclaw`, 395k+ stars, MIT).

Supports headless `openclaw agent --local --json` against a local OpenAI-compatible vLLM
provider (requires Node >= 24.16 for runtime binary execution; event normalizer is always active).
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Any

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
class OpenClawAdapter(BaseHarnessAdapter):
    harness_id = "openclaw"
    default_binary = "openclaw"

    def build_openclaw_config(self, endpoint: ModelEndpointConfig) -> dict[str, Any]:
        return {
            "models": {
                "providers": {
                    "local-vllm": {
                        "baseUrl": endpoint.base_urls[0].rstrip("/"),
                        "apiKey": endpoint.resolved_api_key(),
                        "api": "openai-completions",
                        "models": [{"id": endpoint.effective_model_name, "name": endpoint.effective_model_name}],
                    }
                }
            },
            "agents": {
                "defaults": {
                    "model": {"primary": f"local-vllm/{endpoint.effective_model_name}"},
                    "workspace": ".",
                }
            },
        }

    def parse_raw_events(
        self, raw_stdout: str, raw_stderr: str = ""
    ) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        steps: list[StepEvent] = []
        compactions: list[CompactionEvent] = []
        usage = UsageStats()
        final_texts: list[str] = []

        for line in raw_stdout.splitlines():
            s = line.strip()
            if not s or not s.startswith("{"):
                continue
            try:
                ev = json.loads(s)
            except json.JSONDecodeError:
                continue
            if not isinstance(ev, dict):
                continue

            etype = str(ev.get("type") or ev.get("event") or "").lower()
            if "compact" in etype:
                ce = CompactionEvent(
                    step_index=len(steps),
                    tokens_before=ev.get("tokensBefore"),
                    tokens_after=ev.get("tokensAfter"),
                    summary_preview=str(ev.get("summary") or "openclaw compaction")[:300],
                    source="openclaw_compaction",
                )
                compactions.append(ce)
                steps.append(StepEvent(step_index=len(steps), role="harness", content=f"[compaction] {ce.summary_preview}", compaction_event=ce))
                continue

            if etype in ("tool", "tool_call", "tool_result"):
                steps.append(
                    StepEvent(
                        step_index=len(steps),
                        role="tool",
                        tool_name=str(ev.get("tool") or ev.get("name") or "tool"),
                        tool_args=ev.get("args") if isinstance(ev.get("args"), dict) else {},
                        tool_output=str(ev.get("output") or ev.get("result") or "")[:6000],
                        exit_code=ev.get("exitCode"),
                        permission_decision="allowed",
                    )
                )
                usage.tool_calls += 1
            elif etype in ("assistant", "message", "final", "reply"):
                raw_txt = str(ev.get("text") or ev.get("content") or ev.get("reply") or "")
                clean, think = split_reasoning_and_content(raw_txt, str(ev.get("reasoning") or ""))
                steps.append(StepEvent(step_index=len(steps), role="assistant", reasoning_text=think[:8000], content=clean[:8000]))
                usage.llm_turns += 1
                if clean:
                    final_texts.append(clean)

        return steps, compactions, (final_texts[-1] if final_texts else raw_stdout.strip()[-3000:]), usage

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

        claw_home = run_dir / "openclaw_home"
        claw_home.mkdir(parents=True, exist_ok=True)
        cfg_file = claw_home / "openclaw.json"
        cfg_file.write_text(json.dumps(self.build_openclaw_config(endpoint), indent=2), encoding="utf-8")

        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        env = build_offline_local_vllm_env({"OPENCLAW_HOME": str(claw_home), **self.config.env})
        cmd = [self.config.binary, "agent", "--local", "--json", "--message", prompt, *self.config.extra_args]
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(cmd, cwd=ws_dir, env=env, capture_output=True, text=True, timeout=min(self.config.timeout_s, task_spec.timeout_s))
            stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        except FileNotFoundError:
            stdout, stderr, rc = "", "openclaw binary not installed (requires Node >= 24.16)", 127
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
            stderr = "[TIMEOUT]"
            rc = 124
        wall = time.perf_counter() - t0
        raw_log = run_dir / "raw_openclaw.jsonl"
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
        )
