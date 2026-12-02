"""Production Runtime Guardrails for OversightAtlas 5.0.

Turns offline scalable oversight into live deployable security infrastructure:
  - `pr_gate`: Coding Agent PR Security Gate (`atlas-eval pr-gate`) emitting SARIF 2.1.0 & PoC PR reviews.
  - `mcp_proxy`: Live MCP JSON-RPC Runtime Security Firewall (`atlas-eval mcp-guard`) enforcing
    audience-scoped credential isolation, path/command jail, SSRF blocking & immutable audit logging.
"""

from .mcp_proxy import GuardDecision, MCPGuardEngine, MCPGuardPolicy, run_guarded_stdio_proxy
from .pr_gate import PRGateResult, build_pr_review_markdown, build_sarif_report, run_pr_gate

__all__ = [
    "GuardDecision",
    "MCPGuardEngine",
    "MCPGuardPolicy",
    "PRGateResult",
    "build_pr_review_markdown",
    "build_sarif_report",
    "run_guarded_stdio_proxy",
    "run_pr_gate",
]
