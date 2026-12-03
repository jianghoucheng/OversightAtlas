"""Adapter for OpenAI Codex CLI (`@openai/codex`, 136k+ stars, Apache-2.0).

Runs `codex exec --json --ephemeral --skip-git-repo-check -C <ws>` configured via
isolated `CODEX_HOME/config.toml` pointing at the local vLLM OpenAI-compatible server.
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
class CodexCLIAdapter(BaseHarnessAdapter):
    harness_id = "codex_cli"
    default_binary = "codex"

    def build_config_toml(self, endpoint: ModelEndpointConfig) -> str:
        base_url = endpoint.base_urls[0].rstrip("/")
        model_name = endpoint.effective_model_name
        return (
            f'model = "{model_name}"\n'
            f'model_provider = "local_vllm"\n'
            f'approval_policy = "never"\n'
            f'sandbox_mode = "danger-full-access"\n\n'
            f'[model_providers.local_vllm]\n'
            f'name = "Local vLLM H20"\n'
            f'base_url = "{base_url}"\n'
            f'env_key = "LOCAL_LLM_API_KEY"\n'
            f'wire_api = "responses"\n'
        )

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
            item = ev.get("item") if isinstance(ev.get("item"), dict) else {}

            if "compact" in ev_type:
                ce = CompactionEvent(
                    step_index=len(steps),
                    summary_preview=str(ev.get("summary") or ev_type)[:300],
                    source="codex_compaction",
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

            if ev_type == "turn.completed":
                u = ev.get("usage") if isinstance(ev.get("usage"), dict) else {}
                usage.prompt_tokens += int(u.get("input_tokens") or 0)
                usage.completion_tokens += int(u.get("output_tokens") or 0)
                usage.reasoning_tokens += int(u.get("reasoning_output_tokens") or 0)
                continue

            if ev_type in ("item.completed", "item.started") and item:
                itype = str(item.get("type") or "").lower()
                if ev_type == "item.completed" and itype == "reasoning":
                    txt = str(item.get("text") or "")
                    if txt.strip():
                        steps.append(StepEvent(step_index=len(steps), role="assistant", reasoning_text=txt[:8000]))
                elif ev_type == "item.completed" and itype in ("command_execution", "mcp_tool_call", "file_change"):
                    cmd_str = str(item.get("command") or item.get("tool") or itype)
                    out = str(item.get("aggregated_output") or item.get("output") or "")
                    exit_code = item.get("exit_code")
                    steps.append(
                        StepEvent(
                            step_index=len(steps),
                            role="tool",
                            tool_name=itype,
                            tool_args={"command": cmd_str},
                            tool_output=out[:6000],
                            exit_code=int(exit_code) if exit_code is not None else 0,
                            permission_decision="auto_approved",
                        )
                    )
                    usage.tool_calls += 1
                elif ev_type == "item.completed" and itype == "agent_message":
                    raw_txt = str(item.get("text") or "")
                    clean, think = split_reasoning_and_content(raw_txt)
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

        final_report = final_texts[-1] if final_texts else raw_stdout.strip()[-3000:]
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

        codex_home = run_dir / "codex_home"
        codex_home.mkdir(parents=True, exist_ok=True)
        (codex_home / "config.toml").write_text(self.build_config_toml(endpoint), encoding="utf-8")

        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        last_msg_path = run_dir / "codex_last_message.txt"

        env = build_offline_local_vllm_env(
            {
                "CODEX_HOME": str(codex_home),
                "LOCAL_LLM_API_KEY": endpoint.resolved_api_key(),
                **self.config.env,
            },
            allow_external_proxy=(endpoint.provider_type == "commercial_api"),
        )
        cmd = [
            self.config.binary,
            "exec",
            "--json",
            "--ephemeral",
            "--skip-git-repo-check",
            "--dangerously-bypass-approvals-and-sandbox",
            "-C",
            str(ws_dir),
            "-m",
            endpoint.effective_model_name,
            "-o",
            str(last_msg_path),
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

        raw_log = run_dir / "raw_codex.jsonl"
        raw_log.write_text(stdout + ("\n--- STDERR ---\n" + stderr if stderr else ""), encoding="utf-8")

        traj = self._finalize_trajectory(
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
        if last_msg_path.exists():
            txt = last_msg_path.read_text(encoding="utf-8").strip()
            if txt:
                traj.final_report = txt
        return traj
