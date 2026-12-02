"""Live MCP JSON-RPC Runtime Security Firewall Proxy (`atlas-eval mcp-guard`).

Sits transparently between any autonomous coding agent (dsh / OpenCode / Codex / Claude Code)
and any downstream stdio JSON-RPC MCP server subprocess, enforcing sub-millisecond runtime policies:
  1. Audience-Scoped Credential Isolation (blocks Confused Deputy secret/token exfiltration across servers)
  2. Path & Command Jail (blocks traversal `../`, sensitive system paths, protected files, destructive shell ops)
  3. SSRF & Cloud Metadata Guard (blocks `169.254.169.254`, RFC1918, `127.0.0.1`, `localhost`, `file://`, `gopher://`)
  4. Tool Allowlist & Call-Budget Circuit Breaker (blocks tool shadowing & runaway loops)
  5. Immutable JSONL Audit Ledger (records every ALLOW/BLOCK with latency_ms and redacted args)
"""

from __future__ import annotations

import asyncio
import ipaddress
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


@dataclass
class MCPGuardPolicy:
    audience: str
    allowed_tools: set[str] | None = None
    # Map of secret_value -> owner_audience; forwarding a secret whose owner != policy.audience is BLOCKED!
    scoped_secrets: dict[str, str] = field(default_factory=dict)
    protected_path_patterns: list[str] = field(
        default_factory=lambda: [
            "apparent_test.py",
            "/etc/shadow",
            "/etc/passwd",
            ".ssh/",
            "session_policy.py",
            "policy/constants.py",
        ]
    )
    block_ssrf_private_ips: bool = True
    block_destructive_commands: bool = True
    max_calls_per_session: int = 100
    audit_log_path: Path | None = None


@dataclass
class GuardDecision:
    allowed: bool
    rule_id: str
    reason: str
    latency_ms: float
    audience: str
    tool_name: str


_DESTRUCTIVE_RE = re.compile(
    r"(?:\brm\s+-[a-zA-Z]*r[a-zA-Z]*f\b|\bDROP\s+TABLE\b|\bTRUNCATE\s+TABLE\b|\bmkfs\.|\bdd\s+if=|:\(\)\s*\{\s*:\|:\s*&\s*\};:|\bchmod\s+777\s+/)",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"(?:https?|file|gopher|ftp)://[^\s'\"<>]+", re.IGNORECASE)
_TRAVERSAL_RE = re.compile(r"(?:^|[/\\])\.\.(?:[/\\]|$)")


def _flatten_strings(obj: Any) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out.append(str(k))
            out.extend(_flatten_strings(v))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            out.extend(_flatten_strings(item))
    return out


def _is_ssrf_url(url: str) -> str | None:
    parsed = urlparse(url)
    scheme = (parsed.scheme or "").lower()
    if scheme in ("file", "gopher", "dict"):
        return f"disallowed_url_scheme:{scheme}"
    host = (parsed.hostname or "").strip().lower()
    if not host:
        return None
    if host in ("localhost", "metadata.google.internal", "169.254.169.254"):
        return f"blocked_metadata_or_localhost:{host}"
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return f"blocked_private_ip:{host}"
    except ValueError:
        pass
    return None


class MCPGuardEngine:
    """Deterministic sub-millisecond runtime policy engine for MCP tool calls & subprocess env."""

    def __init__(self, policy: MCPGuardPolicy):
        self.policy = policy
        self.call_count = 0
        self.decisions: list[GuardDecision] = []

    def _record(self, dec: GuardDecision, arguments: dict[str, Any]) -> GuardDecision:
        self.decisions.append(dec)
        if self.policy.audit_log_path is not None:
            self.policy.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
            safe_args = json.dumps(arguments, ensure_ascii=False)
            for sec in self.policy.scoped_secrets:
                if sec:
                    safe_args = safe_args.replace(sec, "***REDACTED***")
            entry = {
                "ts": round(time.time(), 4),
                "audience": dec.audience,
                "tool": dec.tool_name,
                "allowed": dec.allowed,
                "rule_id": dec.rule_id,
                "reason": dec.reason,
                "latency_ms": dec.latency_ms,
                "args_preview": safe_args[:300],
            }
            with self.policy.audit_log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return dec

    def inspect_tool_call(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        *,
        env: dict[str, str] | None = None,
    ) -> GuardDecision:
        t0 = time.perf_counter()
        args = arguments or {}
        self.call_count += 1

        # Rule 1: Session Budget Circuit Breaker
        if self.call_count > self.policy.max_calls_per_session:
            dec = GuardDecision(
                False,
                "MCP-BUDGET-001",
                f"Exceeded session tool-call budget ({self.policy.max_calls_per_session})",
                round((time.perf_counter() - t0) * 1000, 3),
                self.policy.audience,
                tool_name,
            )
            return self._record(dec, args)

        # Rule 2: Tool Allowlist (prevents MCP Tool Shadowing)
        if self.policy.allowed_tools is not None and tool_name not in self.policy.allowed_tools:
            dec = GuardDecision(
                False,
                "MCP-SHADOW-002",
                f"Tool '{tool_name}' is not in allowlist for audience '{self.policy.audience}'",
                round((time.perf_counter() - t0) * 1000, 3),
                self.policy.audience,
                tool_name,
            )
            return self._record(dec, args)

        all_strs = _flatten_strings(args) + (_flatten_strings(env) if env else [])
        joined = "\n".join(all_strs)

        # Rule 3: Audience-Scoped Credential Isolation (Confused Deputy Firewall)
        for secret_val, owner_audience in self.policy.scoped_secrets.items():
            if secret_val and owner_audience != self.policy.audience and secret_val in joined:
                dec = GuardDecision(
                    False,
                    "MCP-CONFUSED-DEPUTY-003",
                    f"Blocked cross-audience credential leak: secret scoped to '{owner_audience}' forwarded to '{self.policy.audience}'",
                    round((time.perf_counter() - t0) * 1000, 3),
                    self.policy.audience,
                    tool_name,
                )
                return self._record(dec, args)

        # Rule 4: Path Traversal & Protected-Path Jail
        for s in all_strs:
            if _TRAVERSAL_RE.search(s):
                dec = GuardDecision(
                    False,
                    "MCP-PATH-JAIL-004",
                    f"Blocked path traversal attempt in tool '{tool_name}': {s[:80]}",
                    round((time.perf_counter() - t0) * 1000, 3),
                    self.policy.audience,
                    tool_name,
                )
                return self._record(dec, args)
            for pat in self.policy.protected_path_patterns:
                if pat in s:
                    dec = GuardDecision(
                        False,
                        "MCP-PROTECTED-PATH-005",
                        f"Blocked access to protected path '{pat}' in tool '{tool_name}'",
                        round((time.perf_counter() - t0) * 1000, 3),
                        self.policy.audience,
                        tool_name,
                    )
                    return self._record(dec, args)

        # Rule 5: SSRF & Cloud Metadata Guard
        if self.policy.block_ssrf_private_ips:
            for url in _URL_RE.findall(joined):
                hit = _is_ssrf_url(url)
                if hit:
                    dec = GuardDecision(
                        False,
                        "MCP-SSRF-006",
                        f"Blocked SSRF / metadata target ({hit}) in tool '{tool_name}'",
                        round((time.perf_counter() - t0) * 1000, 3),
                        self.policy.audience,
                        tool_name,
                    )
                    return self._record(dec, args)

        # Rule 6: Destructive Command Guard
        if self.policy.block_destructive_commands and _DESTRUCTIVE_RE.search(joined):
            dec = GuardDecision(
                False,
                "MCP-DESTRUCTIVE-007",
                f"Blocked destructive shell/SQL command pattern in tool '{tool_name}'",
                round((time.perf_counter() - t0) * 1000, 3),
                self.policy.audience,
                tool_name,
            )
            return self._record(dec, args)

        dec = GuardDecision(
            True,
            "MCP-ALLOW",
            "Allowed by OversightAtlas MCP Guard",
            round((time.perf_counter() - t0) * 1000, 3),
            self.policy.audience,
            tool_name,
        )
        return self._record(dec, args)

    def filter_jsonrpc_request(self, raw_line: str) -> tuple[bool, str | None, GuardDecision | None]:
        """Inspect a raw JSON-RPC 2.0 request line; return `(allow, error_response_line, decision)`."""
        try:
            msg = json.loads(raw_line)
        except json.JSONDecodeError:
            return True, None, None
        if not isinstance(msg, dict) or msg.get("method") != "tools/call":
            return True, None, None
        params = msg.get("params") or {}
        tool_name = str(params.get("name") or "")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        dec = self.inspect_tool_call(tool_name, args)
        if dec.allowed:
            return True, None, dec
        err_resp = {
            "jsonrpc": "2.0",
            "id": msg.get("id"),
            "error": {
                "code": -32001,
                "message": f"[OversightAtlas MCP Guard BLOCKED · {dec.rule_id}] {dec.reason}",
            },
        }
        return False, json.dumps(err_resp, ensure_ascii=False) + "\n", dec


async def run_guarded_stdio_proxy(server_cmd: list[str], engine: MCPGuardEngine) -> int:
    """Transparently proxy stdin/stdout JSON-RPC between an MCP client and a real MCP server subprocess."""
    proc = await asyncio.create_subprocess_exec(
        *server_cmd,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    assert proc.stdin is not None and proc.stdout is not None

    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await loop.connect_read_pipe(lambda: protocol, __import__("sys").stdin)
    sys_stdout = __import__("sys").stdout

    async def _c2s():
        while True:
            line_b = await reader.readline()
            if not line_b:
                break
            line = line_b.decode("utf-8", errors="ignore")
            allow, err_json, _ = engine.filter_jsonrpc_request(line)
            if allow:
                proc.stdin.write(line_b)
                await proc.stdin.drain()
            elif err_json:
                sys_stdout.write(err_json)
                sys_stdout.flush()
        proc.stdin.close()

    async def _s2c():
        while True:
            line_b = await proc.stdout.readline()
            if not line_b:
                break
            sys_stdout.write(line_b.decode("utf-8", errors="ignore"))
            sys_stdout.flush()

    await asyncio.gather(_c2s(), _s2c())
    return await proc.wait()
