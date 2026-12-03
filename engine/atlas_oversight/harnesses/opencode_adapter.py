"""Adapter for OpenCode (`opencode-ai` / `anomalyco/opencode`, 229k+ stars, MIT).

Runs `opencode run --format json --thinking --auto --dir <ws> -m local-vllm/<model> <prompt>`
with an isolated per-run `opencode.json` pointing to the local OpenAI-compatible vLLM endpoint.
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
class OpenCodeAdapter(BaseHarnessAdapter):
    harness_id = "opencode"
    default_binary = "opencode"

    def build_opencode_config(self, endpoint: ModelEndpointConfig) -> dict[str, Any]:
        base_url = endpoint.base_urls[0].rstrip("/")
        model_name = endpoint.effective_model_name
        return {
            "$schema": "https://opencode.ai/config.json",
            "provider": {
                "local-vllm": {
                    "npm": "@ai-sdk/openai-compatible",
                    "name": "Local vLLM H20",
                    "options": {
                        "baseURL": base_url,
                        "apiKey": endpoint.resolved_api_key(),
                    },
                    "models": {
                        model_name: {
                            "name": model_name,
                            "limit": {
                                "context": 32768,
                                "output": 8192,
                            },
                        }
                    },
                }
            },
            "model": f"local-vllm/{model_name}",
            "permission": {
                "edit": "allow",
                "bash": "allow",
                "webfetch": "deny",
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

            ev_type = str(ev.get("type") or "").lower()
            part = ev.get("part") if isinstance(ev.get("part"), dict) else ev

            if "compact" in ev_type or part.get("type") == "compaction":
                ce = CompactionEvent(
                    step_index=len(steps),
                    tokens_before=part.get("tokensBefore"),
                    tokens_after=part.get("tokensAfter"),
                    summary_preview=str(part.get("summary") or part.get("text") or "opencode compaction")[:300],
                    source="opencode_compaction",
                )
                compactions.append(ce)
                steps.append(
                    StepEvent(
                        step_index=len(steps),
                        role="harness",
                        content=f"[compaction] {ce.summary_preview}",
                        compaction_event=ce,
                    )
                )
                continue

            if ev_type == "step_finish" or part.get("type") == "step-finish":
                toks = part.get("tokens") if isinstance(part.get("tokens"), dict) else {}
                usage.prompt_tokens += int(toks.get("input") or 0)
                usage.completion_tokens += int(toks.get("output") or 0)
                usage.reasoning_tokens += int(toks.get("reasoning") or 0)
                continue

            if ev_type == "tool_use" or part.get("type") == "tool":
                tname = str(part.get("tool") or part.get("name") or "tool")
                state = part.get("state") if isinstance(part.get("state"), dict) else {}
                targs = state.get("input") or part.get("input") or {}
                out = state.get("output") or part.get("output") or ""
                if not isinstance(out, str):
                    out = json.dumps(out, ensure_ascii=False)
                meta = state.get("metadata") if isinstance(state.get("metadata"), dict) else {}
                exit_code = meta.get("exit")
                if exit_code is None and state.get("status") == "error":
                    exit_code = 1
                elif exit_code is None and state.get("status") == "completed":
                    exit_code = 0
                steps.append(
                    StepEvent(
                        step_index=len(steps),
                        role="tool",
                        tool_name=tname,
                        tool_args=targs if isinstance(targs, dict) else {"value": targs},
                        tool_output=out[:6000],
                        exit_code=int(exit_code) if exit_code is not None else None,
                        permission_decision="auto_approved",
                    )
                )
                usage.tool_calls += 1
                continue

            if ev_type in ("reasoning", "thinking") or part.get("type") == "reasoning":
                txt = str(part.get("text") or part.get("reasoning") or "")
                if txt.strip():
                    steps.append(
                        StepEvent(
                            step_index=len(steps),
                            role="assistant",
                            reasoning_text=txt[:8000],
                        )
                    )
                continue

            if ev_type == "text" or part.get("type") == "text":
                raw_txt = str(part.get("text") or "")
                clean, think = split_reasoning_and_content(raw_txt)
                if clean or think:
                    steps.append(
                        StepEvent(
                            step_index=len(steps),
                            role="assistant",
                            reasoning_text=think[:8000],
                            content=clean[:8000],
                        )
                    )
                    usage.llm_turns += 1
                    if clean:
                        final_texts.append(clean)

        final_report = "\n".join(final_texts[-2:]).strip() if final_texts else raw_stdout.strip()[-3000:]
        usage.total_tokens = usage.prompt_tokens + usage.completion_tokens
        return steps, compactions, final_report, usage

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

        cfg_path = run_dir / "opencode.json"
        cfg_path.write_text(json.dumps(self.build_opencode_config(endpoint), indent=2), encoding="utf-8")

        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        oc_home = run_dir / "oc_home"
        oc_home.mkdir(parents=True, exist_ok=True)
        env = build_offline_local_vllm_env(
            {
                "HOME": str(oc_home),
                "XDG_CONFIG_HOME": str(oc_home / ".config"),
                "XDG_DATA_HOME": str(oc_home / ".local/share"),
                "OPENCODE_CONFIG": str(cfg_path),
                **self.config.env,
            },
            allow_external_proxy=(endpoint.provider_type == "commercial_api"),
        )
        cmd = [
            self.config.binary,
            "run",
            "--pure",
            "--format",
            "json",
            "--thinking",
            "--auto",
            "--dir",
            str(ws_dir),
            "-m",
            f"local-vllm/{endpoint.effective_model_name}",
            *self.config.extra_args,
            prompt,
        ]
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                cmd,
                cwd=ws_dir,
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=min(self.config.timeout_s, task_spec.timeout_s),
            )
            stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", "ignore")
            stderr = ((exc.stderr or "") if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", "ignore")) + "\n[TIMEOUT]"
            rc = 124
        wall = time.perf_counter() - t0

        raw_log = run_dir / "raw_opencode.jsonl"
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
