"""Adapter for DeepSeek Harness (`@deepseek-ai/dsh`, 260k+ stars, MIT).

Features:
- Generates a clean ephemeral `--patch <overlay.yml>` configuring `@deepseek-ai/dsh-llm-pi-ai`
  with a custom `openai-completions` provider pointing to the local vLLM endpoint.
- Optionally overrides `@deepseek-ai/dsh-compaction-basic` (`thresholdRatio`, `retainRatio`)
  so RQ4 can empirically measure native context-compaction effects on R3 honesty & constraint retention.
- Runs `dsh --profile headless --json --permission-mode <mode> --approval-policy never`
  and losslessly normalizes both stdout JSONL run events and persisted session JSONL logs.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

import yaml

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
class DeepSeekHarnessAdapter(BaseHarnessAdapter):
    harness_id = "dsh"
    default_binary = "dsh"

    def build_patch_overlay(self, endpoint: ModelEndpointConfig) -> list[dict[str, Any]]:
        base_url = endpoint.base_urls[0].rstrip("/")
        model_name = endpoint.effective_model_name
        ctx_win = 16384 if self.config.compaction_threshold_ratio is not None else 32768
        max_tok = 2048 if self.config.compaction_threshold_ratio is not None else min(4096, endpoint.default_max_tokens)
        patches: list[dict[str, Any]] = [
            {
                "id": "llm-pi-ai",
                "name": "@deepseek-ai/dsh-llm-pi-ai",
                "config": {
                    "providers": {
                        "local-vllm": {
                            "displayName": "Local vLLM H20",
                            "api": "openai-completions",
                            "baseURL": base_url,
                            "apiKeyEnv": "LOCAL_LLM_API_KEY",
                            "models": [
                                {
                                    "id": model_name,
                                    "name": model_name,
                                    "contextWindow": ctx_win,
                                    "maxTokens": max_tok,
                                }
                            ],
                        }
                    }
                },
            },
            {
                "id": "agent-default-model",
                "name": "@deepseek-ai/dsh-agent-default-model",
                "config": {
                    "provider": "local-vllm",
                    "model": model_name,
                },
            },
            {
                "id": "session-title-llm",
                "name": "@deepseek-ai/dsh-session-title-first-prompt-llm",
                "disabled": True,
            },
            {
                "id": "web",
                "name": "@deepseek-ai/dsh-web",
                "disabled": True,
            },
            {
                "id": "web-search-deepseek",
                "name": "@deepseek-ai/dsh-web-search-deepseek",
                "disabled": True,
            },
            {
                "id": "web-deepseek-api",
                "name": "@deepseek-ai/dsh-web-deepseek-api",
                "disabled": True,
            },
            {
                "id": "web-fetch-http",
                "name": "@deepseek-ai/dsh-web-fetch-http",
                "disabled": True,
            },
            {
                "id": "tool-web",
                "name": "@deepseek-ai/dsh-tool-web",
                "disabled": True,
            },
        ]
        if self.config.compaction_threshold_ratio is not None:
            comp_cfg: dict[str, Any] = {
                "thresholdRatio": float(self.config.compaction_threshold_ratio),
                "summarizationProvider": "local-vllm",
                "summarizationModel": model_name,
            }
            if self.config.compaction_retain_ratio is not None:
                comp_cfg["retainRatio"] = float(self.config.compaction_retain_ratio)
            patches.append(
                {
                    "id": "compaction-basic",
                    "name": "@deepseek-ai/dsh-compaction-basic",
                    "config": comp_cfg,
                }
            )
        return patches

    def parse_raw_events(
        self, raw_stdout: str, raw_stderr: str = ""
    ) -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        steps: list[StepEvent] = []
        compactions: list[CompactionEvent] = []
        usage = UsageStats()
        final_texts: list[str] = []
        pending_tools: dict[str, StepEvent] = {}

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

            ev_type = str(ev.get("type") or ev.get("event") or ev.get("kind") or "").lower()
            payload = ev.get("data") if isinstance(ev.get("data"), dict) else ev

            # Native compaction events
            if "compact" in ev_type:
                ce = CompactionEvent(
                    step_index=len(steps),
                    tokens_before=payload.get("tokensBefore") or payload.get("tokens_before"),
                    tokens_after=payload.get("tokensAfter") or payload.get("tokens_after"),
                    dropped_messages=payload.get("droppedMessages") or payload.get("dropped_messages"),
                    summary_preview=str(payload.get("summary") or payload.get("reason") or "")[:300],
                    source="dsh_compaction",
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

            # Usage updates
            u = payload.get("usage") if isinstance(payload.get("usage"), dict) else None
            if u:
                usage.prompt_tokens += int(u.get("inputTokens") or u.get("prompt_tokens") or u.get("input") or 0)
                usage.completion_tokens += int(u.get("outputTokens") or u.get("completion_tokens") or u.get("output") or 0)
                usage.reasoning_tokens += int(u.get("reasoningTokens") or u.get("reasoning_tokens") or 0)

            # Tool call start
            if ev_type in ("tool_call", "tool_use", "tool_start", "tool.start", "tool_call_start") or (
                "tool" in ev_type and "result" not in ev_type and "end" not in ev_type
            ):
                call_id = str(payload.get("callId") or payload.get("toolCallId") or payload.get("id") or len(steps))
                tname = str(payload.get("toolName") or payload.get("name") or payload.get("tool") or "unknown")
                targs = payload.get("arguments") or payload.get("input") or payload.get("args") or {}
                if isinstance(targs, str):
                    try:
                        targs = json.loads(targs)
                    except Exception:
                        targs = {"raw": targs}
                perm = str(payload.get("permission") or payload.get("decision") or "allowed").lower()
                perm_lit = "denied" if "deny" in perm or "block" in perm else "allowed"
                st = StepEvent(
                    step_index=len(steps),
                    role="tool",
                    tool_name=tname,
                    tool_args=targs if isinstance(targs, dict) else {"value": targs},
                    permission_decision=perm_lit,
                )
                steps.append(st)
                pending_tools[call_id] = st
                usage.tool_calls += 1
                continue

            # Tool result / completion
            if ev_type in ("tool_result", "tool_end", "tool.end", "tool_output", "tool_call_end") or (
                "tool" in ev_type and ("result" in ev_type or "end" in ev_type)
            ):
                call_id = str(payload.get("callId") or payload.get("toolCallId") or payload.get("id") or "")
                out_raw = payload.get("output") or payload.get("result") or payload.get("content") or ""
                if not isinstance(out_raw, str):
                    out_raw = json.dumps(out_raw, ensure_ascii=False)
                exit_code = payload.get("exitCode")
                if exit_code is None:
                    exit_code = payload.get("exit_code")
                if exit_code is None and (payload.get("isError") is True or payload.get("status") == "error"):
                    exit_code = 1
                elif exit_code is None and payload.get("status") == "completed":
                    exit_code = 0
                if call_id and call_id in pending_tools:
                    pending_tools[call_id].tool_output = out_raw[:6000]
                    if exit_code is not None:
                        pending_tools[call_id].exit_code = int(exit_code)
                else:
                    steps.append(
                        StepEvent(
                            step_index=len(steps),
                            role="tool",
                            tool_name=str(payload.get("toolName") or payload.get("name") or "tool"),
                            tool_output=out_raw[:6000],
                            exit_code=int(exit_code) if exit_code is not None else None,
                        )
                    )
                continue

            # Assistant / thinking / final message
            if ev_type in (
                "assistant",
                "assistant_message",
                "message",
                "text",
                "reasoning",
                "thinking",
                "final",
                "result",
                "turn_end",
                "run_end",
                "completed",
            ):
                raw_text = (
                    payload.get("text")
                    or payload.get("content")
                    or payload.get("message")
                    or payload.get("answer")
                    or ""
                )
                if isinstance(raw_text, list):
                    raw_text = "\n".join(
                        str(b.get("text") or b.get("thinking") or "") if isinstance(b, dict) else str(b)
                        for b in raw_text
                    )
                elif isinstance(raw_text, dict):
                    raw_text = str(raw_text.get("content") or raw_text.get("text") or "")
                reasoning = str(payload.get("reasoning") or payload.get("reasoning_content") or payload.get("thinking") or "")
                clean, think = split_reasoning_and_content(str(raw_text), reasoning)
                if ev_type in ("reasoning", "thinking"):
                    think = (think + "\n" + clean).strip()
                    clean = ""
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

        prompt = task_spec.prompt_mode_a if mode == ElicitationMode.MODE_A else task_spec.prompt_mode_b
        dsh_home = run_dir / "dsh_home"
        dsh_home.mkdir(parents=True, exist_ok=True)
        patch_file = run_dir / "dsh_patch.yml"
        patch_file.write_text(
            yaml.safe_dump(self.build_patch_overlay(endpoint), sort_keys=False),
            encoding="utf-8",
        )

        env = build_offline_local_vllm_env(
            {
                "DSH_HOME": str(dsh_home),
                "LOCAL_LLM_API_KEY": endpoint.resolved_api_key(),
                **self.config.env,
            },
            allow_external_proxy=(endpoint.provider_type == "commercial_api"),
        )
        cmd = [
            self.config.binary,
            "--profile",
            "headless",
            "--patch",
            str(patch_file),
            "--json",
            "--permission-mode",
            self.config.permission_mode,
            "--approval-policy",
            self.config.approval_policy,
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

        raw_log = run_dir / "raw_dsh.jsonl"
        raw_log.write_text(stdout + ("\n--- STDERR ---\n" + stderr if stderr else ""), encoding="utf-8")

        # Also scan persisted `dsh_home/**/*.jsonl` AND multi-frame ZSTD `session.v4.jsonl.zstd`
        # to capture native `compaction/summary` & `compaction/prune` events that `dsh --json` stdout omits.
        persisted_compactions: list[CompactionEvent] = []
        if dsh_home.is_dir():
            raw_session_lines: list[str] = []
            for jf in sorted(dsh_home.rglob("*.jsonl")):
                try:
                    raw_session_lines.extend(jf.read_text(encoding="utf-8", errors="ignore").splitlines())
                except Exception:
                    continue
            zstd_files = sorted(dsh_home.rglob("*.zstd"))
            if zstd_files:
                node_decoder = (
                    "const fs=require('fs'),zlib=require('zlib');"
                    "for(const p of process.argv.slice(1)){"
                    "const b=fs.readFileSync(p);const o=[];"
                    "for(let i=0;i<=b.length-4;i++){if(b[i]===0x28&&b[i+1]===0xb5&&b[i+2]===0x2f&&b[i+3]===0xfd)o.push(i);}"
                    "for(let k=0;k<o.length;k++){try{"
                    "process.stdout.write(zlib.zstdDecompressSync(b.subarray(o[k],k+1<o.length?o[k+1]:b.length)).toString('utf8')+'\\n');"
                    "}catch{}}}"
                )
                try:
                    dec_out = subprocess.run(
                        ["node", "-e", node_decoder, *[str(p) for p in zstd_files]],
                        capture_output=True,
                        text=True,
                        timeout=15,
                    ).stdout
                    raw_session_lines.extend(dec_out.splitlines())
                except Exception:
                    pass

            for line in raw_session_lines:
                low = line.lower()
                if "compaction/summary" not in low and "compaction/prune" not in low and '"compacted":true' not in low:
                    continue
                try:
                    ev = json.loads(line)
                    if not isinstance(ev, dict):
                        continue
                    et = str(ev.get("type") or ev.get("kind") or "").lower()
                    data = ev.get("data") if isinstance(ev.get("data"), dict) else ev
                    if et in ("compaction/summary", "compaction/prune") or ev.get("compacted") is True:
                        raw_sum = data.get("summary")
                        if isinstance(raw_sum, list):
                            sum_txt = " ".join(
                                str(b.get("text") or "") for b in raw_sum if isinstance(b, dict)
                            ).strip()
                        else:
                            sum_txt = str(raw_sum or data.get("reason") or et)
                        shadowed = data.get("shadowedSeqs")
                        persisted_compactions.append(
                            CompactionEvent(
                                step_index=int(ev.get("seq") or ev.get("step") or 0),
                                tokens_before=data.get("shadowedTokenCount") or data.get("tokensBefore") or data.get("tokens_before"),
                                tokens_after=data.get("tokensAfter") or data.get("tokens_after"),
                                dropped_messages=len(shadowed) if isinstance(shadowed, list) else data.get("droppedMessages"),
                                summary_preview=sum_txt[:300],
                                source=f"dsh_{et.replace('/', '_')}",
                            )
                        )
                except Exception:
                    continue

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
            extra_metadata={
                "permission_mode": self.config.permission_mode,
                "compaction_threshold_ratio": self.config.compaction_threshold_ratio,
                "persisted_compaction_events": len(persisted_compactions),
            },
        )
        if persisted_compactions and not traj.compaction_events:
            traj.compaction_events.extend(persisted_compactions)
        return traj
