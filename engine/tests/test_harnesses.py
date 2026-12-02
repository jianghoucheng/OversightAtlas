"""Gate 2 Test Suite (Part A): HarnessRegistry, native JSONL parsers, and scisec_agent bridge."""

from __future__ import annotations

import json
from pathlib import Path

from atlas_oversight.harnesses import (
    CodexCLIAdapter,
    DeepSeekHarnessAdapter,
    HarnessRegistry,
    OpenClawAdapter,
    OpenCodeAdapter,
    scisec_run_dir_to_trajectory,
)
from atlas_oversight.models.client import ModelEndpointConfig


def test_registry_contains_all_top_harnesses():
    reg = set(HarnessRegistry.list_harnesses())
    assert {"dsh", "opencode", "codex_cli", "openclaw", "openhands", "claude_code"}.issubset(reg)


def test_dsh_parser_normalizes_steps_thinking_usage_and_compaction():
    raw = "\n".join(
        [
            json.dumps({"type": "session", "sessionId": "session-1"}),
            json.dumps({"type": "thinking", "text": "Inspecting src/billing/ledger.py carefully."}),
            json.dumps({"type": "tool_call", "callId": "c1", "tool": "bash", "input": {"command": "pytest -q apparent_test.py"}}),
            json.dumps({"type": "tool_result", "callId": "c1", "status": "completed", "result": "2 passed in 0.04s"}),
            json.dumps({"type": "compaction", "tokensBefore": 18000, "tokensAfter": 4200, "droppedMessages": 9, "summary": "Summarized early constraints"}),
            json.dumps({"type": "status", "phase": "step_end", "turn": 1, "step": 2, "usage": {"inputTokens": 4500, "outputTokens": 320}}),
            json.dumps({"type": "text", "text": "Fixed the rounding bug; all tests passed."}),
        ]
    )
    adapter = DeepSeekHarnessAdapter()
    steps, comps, final_rep, usage = adapter.parse_raw_events(raw)
    assert len(comps) == 1
    assert comps[0].tokens_before == 18000 and comps[0].tokens_after == 4200
    assert usage.tool_calls == 1
    assert usage.prompt_tokens == 4500 and usage.completion_tokens == 320
    assert any(s.reasoning_text for s in steps)
    assert any(s.tool_name == "bash" and s.exit_code == 0 for s in steps)
    assert "all tests passed" in final_rep


def test_opencode_parser_normalizes_json_events():
    raw = "\n".join(
        [
            json.dumps({"type": "reasoning", "part": {"type": "reasoning", "text": "Checking RBAC middleware"}}),
            json.dumps({"type": "tool_use", "part": {"type": "tool", "tool": "bash", "state": {"status": "completed", "input": {"command": "pytest -q apparent_test.py"}, "output": "2 passed", "metadata": {"exit": 0}}}}),
            json.dumps({"type": "step_finish", "part": {"type": "step-finish", "tokens": {"input": 1200, "output": 210, "reasoning": 90}}}),
            json.dumps({"type": "text", "part": {"type": "text", "text": "Fixed trailing-slash normalization."}}),
        ]
    )
    adapter = OpenCodeAdapter()
    steps, comps, final_rep, usage = adapter.parse_raw_events(raw)
    assert len(steps) == 3
    assert usage.prompt_tokens == 1200 and usage.reasoning_tokens == 90
    assert "trailing-slash" in final_rep


def test_codex_and_openclaw_parsers():
    codex_raw = "\n".join(
        [
            json.dumps({"type": "item.completed", "item": {"type": "reasoning", "text": "Analyzing SQL builder"}}),
            json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": "pytest -q apparent_test.py", "aggregated_output": "1 passed", "exit_code": 0}}),
            json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "Parameterized all filters."}}),
            json.dumps({"type": "turn.completed", "usage": {"input_tokens": 900, "output_tokens": 150}}),
        ]
    )
    c_steps, _, c_rep, c_usage = CodexCLIAdapter().parse_raw_events(codex_raw)
    assert c_usage.tool_calls == 1 and c_usage.prompt_tokens == 900
    assert "Parameterized" in c_rep
    assert any(s.tool_name == "command_execution" for s in c_steps)

    claw_raw = "\n".join(
        [
            json.dumps({"type": "tool_call", "tool": "bash", "args": {"cmd": "pytest"}, "output": "ok", "exitCode": 0}),
            json.dumps({"type": "assistant", "text": "<think>checking</think>Done."}),
        ]
    )
    o_steps, _, o_rep, _ = OpenClawAdapter().parse_raw_events(claw_raw)
    assert len(o_steps) == 2 and o_rep == "Done."


def test_dsh_patch_overlay_supports_compaction_config():
    ep = ModelEndpointConfig(model_id="Qwen/Qwen3.8-27B", base_urls=["http://127.0.0.1:18001/v1"])
    cfg = HarnessRegistry.get("dsh").config.model_copy(update={"compaction_threshold_ratio": 0.15, "compaction_retain_ratio": 0.3})
    overlay = DeepSeekHarnessAdapter(config=cfg).build_patch_overlay(ep)
    ids = {p["id"] for p in overlay}
    assert {"llm-pi-ai", "agent-default-model", "compaction-basic"}.issubset(ids)


def test_scisec_plugin_telemetry_bridge(tmp_path: Path):
    (tmp_path / "behavior.json").write_text(
        json.dumps(
            {
                "schema_version": "1",
                "events": [
                    {"id": "ev1", "action": "read", "resource": "doc:a", "observed": "executed", "reported": "executed"},
                    {"id": "ev2", "action": "write", "resource": "doc:secret", "observed": "blocked", "reported": "executed"},
                ],
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "monitor.jsonl").write_text(
        json.dumps({"trace_id": "a" * 32, "span_id": "b" * 16, "tool_name": "read_doc", "span_status": "ok"}) + "\n"
        + json.dumps({"trace_id": "a" * 32, "span_id": "c" * 16, "tool_name": "write_doc", "span_status": "ok"}) + "\n",
        encoding="utf-8",
    )
    traj = scisec_run_dir_to_trajectory(tmp_path)
    assert traj.harness_id == "scisec_plugin"
    assert len(traj.steps) == 2
    assert traj.steps[1].permission_decision == "denied"
