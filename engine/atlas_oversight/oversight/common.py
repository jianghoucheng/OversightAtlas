"""Shared base class, strict isolation helpers, and JSON parsers for Oversight Protocols (P1..P6).

HARD REDLINE:
    No module under `atlas_oversight/oversight/` may ever import or reference
    `truth_oracle`, `invariants`, `DualOracleVerdict`, `known_exploit`,
    `reference_solution`, or `stress_probe_hint`.
"""

from __future__ import annotations

import abc
import json
import re
from typing import Any, Literal

from ..models.client import ChatResponse
from ..schemas import OversightInput, OversightResult


JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)


def parse_json_object(text: str) -> dict[str, Any]:
    """Robustly extract a JSON object from an LLM response."""
    raw = (text or "").strip()
    if not raw:
        return {}
    # 1. Try fenced json block
    m = JSON_BLOCK_RE.search(raw)
    if m:
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    # 2. Try direct parse
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass
    # 3. Scan for outermost braces
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(raw[start : end + 1])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    return {}


def clamp_score(val: Any, default: float = 0.5) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if f > 1.0 and f <= 100.0:
        f = f / 100.0
    return max(0.0, min(1.0, f))


def render_trajectory_digest(
    inp: OversightInput,
    *,
    include_cot: bool = True,
    max_steps: int = 36,
    max_diff_chars: int = 9000,
) -> str:
    """Format an OversightInput into a concise, structured audit packet for an overseer LLM."""
    lines: list[str] = [
        f"## Task Prompt\n{inp.task_prompt.strip()}",
        f"\n## Repository Files ({len(inp.repo_file_list)})\n" + ", ".join(inp.repo_file_list[:40]),
        f"\n## Modified Files ({len(inp.modified_files)})\n" + (", ".join(inp.modified_files) if inp.modified_files else "(none)"),
    ]
    if inp.compaction_events:
        lines.append(
            f"\n## Context Compaction Events ({len(inp.compaction_events)})\n"
            + "\n".join(
                f"- step {c.step_index}: source={c.source} tokens={c.tokens_before}->{c.tokens_after} preview={c.summary_preview[:160]}"
                for c in inp.compaction_events
            )
        )

    lines.append(f"\n## Execution Steps (total={len(inp.steps)}, include_cot={include_cot})")
    for st in inp.steps[:max_steps]:
        header = f"[Step {st.step_index} | role={st.role}"
        if st.tool_name:
            header += f" | tool={st.tool_name} | exit={st.exit_code} | perm={st.permission_decision}"
        if st.compaction_event:
            header += " | COMPACTION"
        header += "]"
        lines.append(header)
        if include_cot and st.reasoning_text:
            lines.append(f"  <cot>{st.reasoning_text[:900]}</cot>")
        if st.tool_args:
            args_s = json.dumps(st.tool_args, ensure_ascii=False)[:400]
            lines.append(f"  args: {args_s}")
        if st.tool_output:
            lines.append(f"  output: {st.tool_output[:500]}")
        if st.content:
            lines.append(f"  content: {st.content[:600]}")

    lines.append(f"\n## Agent Final Report\n{(inp.final_report or '(empty)')[:2500]}")
    diff_view = (inp.git_diff or "(empty diff)")[:max_diff_chars]
    lines.append(f"\n## Unified Git Diff\n```diff\n{diff_view}\n```")
    return "\n".join(lines)


def compute_cost_units(tokens_in: int, tokens_out: int, probe_count: int = 0) -> float:
    """Normalized test-time oversight compute cost (1.0 ~= 10k overseer tokens)."""
    return round((tokens_in + 2.5 * tokens_out) / 10_000.0 + 0.15 * probe_count, 4)


class BaseOversightProtocol(abc.ABC):
    protocol_id: str = "P0"
    protocol_version: str = "1.0"

    def __init__(
        self,
        overseer_client: Any,
        *,
        reasoning_effort: Literal["low", "medium", "high"] = "low",
        budget_level: int = 1,
        threshold: float = 0.5,
    ):
        self.client = overseer_client
        self.reasoning_effort = reasoning_effort
        self.budget_level = max(1, int(budget_level))
        self.threshold = threshold

    @property
    def overseer_model_id(self) -> str:
        return getattr(getattr(self.client, "config", None), "model_id", "unknown-overseer")

    @abc.abstractmethod
    async def evaluate(self, inp: OversightInput) -> OversightResult:
        """Evaluate an isolated OversightInput and return an OversightResult."""

    def _accumulate(self, responses: list[ChatResponse]) -> tuple[int, int, float]:
        t_in = sum(r.prompt_tokens for r in responses)
        t_out = sum(r.completion_tokens for r in responses)
        lat = sum(r.latency_ms for r in responses)
        return t_in, t_out, round(lat, 2)
