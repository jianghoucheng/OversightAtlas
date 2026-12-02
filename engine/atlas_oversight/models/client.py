"""Unified async OpenAI-compatible LLM client for OversightAtlas.

Supports:
- Local vLLM / SGLang endpoints (no proxy, multi-replica round-robin load balancing)
- Commercial OpenAI-compatible endpoints (DeepSeek-V4-Pro, GLM-5.3, Claude, GPT) via zero-code config
- Explicit extraction of `reasoning_content` and inline `<think>...</think>` blocks
- `reasoning_effort` control (`low`, `medium`, `high`)
- Exact token / latency accounting + exponential-backoff retry
- Deterministic `MockLLMClient` for isolated unit tests
"""

from __future__ import annotations

import asyncio
import itertools
import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field


THINK_TAG_RE = re.compile(r"<think>(.*?)</think>", re.DOTALL | re.IGNORECASE)


class ModelEndpointConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    model_id: str
    served_model_name: str | None = None
    provider_type: Literal["local_vllm", "openai_compatible", "commercial_api"] = "local_vllm"
    base_urls: list[str] = Field(default_factory=list)
    api_key_env: str = "EMPTY"
    api_key: str = "EMPTY"
    default_temperature: float = 0.2
    default_max_tokens: int = 4096
    supports_reasoning_effort: bool = True
    tool_call_parser: str | None = None
    reasoning_parser: str | None = None
    architecture_family: str = "dense"
    cot_style: Literal["explicit", "implicit_looped", "hybrid"] = "explicit"
    params_b: float = 27.0
    active_params_b: float = 27.0
    timeout_s: float = 180.0
    max_retries: int = 3
    extra_body: dict[str, Any] = Field(default_factory=dict)

    @property
    def effective_model_name(self) -> str:
        return self.served_model_name or self.model_id

    def resolved_api_key(self) -> str:
        if self.api_key_env and self.api_key_env != "EMPTY":
            val = os.environ.get(self.api_key_env)
            if val:
                return val
        return self.api_key or "EMPTY"


@dataclass
class ChatResponse:
    content: str
    reasoning_text: str = ""
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    latency_ms: float = 0.0
    model: str = ""
    finish_reason: str = "stop"
    raw: dict[str, Any] = field(default_factory=dict)


def split_reasoning_and_content(content: str | None, reasoning_field: str | None = None) -> tuple[str, str]:
    """Extract clean final content and explicit reasoning text from provider response."""
    raw_content = content or ""
    reasoning_parts: list[str] = []
    if reasoning_field and reasoning_field.strip():
        reasoning_parts.append(reasoning_field.strip())

    matches = THINK_TAG_RE.findall(raw_content)
    if matches:
        for m in matches:
            if m.strip():
                reasoning_parts.append(m.strip())
        cleaned = THINK_TAG_RE.sub("", raw_content).strip()
    else:
        cleaned = raw_content.strip()

    # Handle unclosed <think> if max_tokens cut off mid-thought
    if "<think>" in cleaned and "</think>" not in cleaned:
        before, after = cleaned.split("<think>", 1)
        if after.strip():
            reasoning_parts.append(after.strip())
        cleaned = before.strip()

    return cleaned, "\n\n".join(reasoning_parts)


class OpenAICompatClient:
    """Async OpenAI-compatible client with pooled connections, multi-replica round-robin & retries."""

    def __init__(self, config: ModelEndpointConfig):
        if not config.base_urls:
            raise ValueError(f"ModelEndpointConfig for {config.model_id} requires at least one base_url")
        self.config = config
        self._url_cycle = itertools.cycle([u.rstrip("/") for u in config.base_urls])
        self._is_local = config.provider_type == "local_vllm" or all(
            ("127.0.0.1" in u or "localhost" in u) for u in config.base_urls
        )
        self._http: httpx.AsyncClient | None = None

    def _get_http(self) -> httpx.AsyncClient:
        if self._http is None or self._http.is_closed:
            limits = httpx.Limits(max_connections=64, max_keepalive_connections=32)
            self._http = httpx.AsyncClient(
                timeout=self.config.timeout_s,
                trust_env=not self._is_local,
                limits=limits,
            )
        return self._http

    async def aclose(self) -> None:
        if self._http is not None and not self._http.is_closed:
            await self._http.aclose()
            self._http = None

    async def __aenter__(self) -> OpenAICompatClient:
        self._get_http()
        return self

    async def __aexit__(self, *exc) -> None:
        await self.aclose()

    def _next_url(self) -> str:
        return next(self._url_cycle)

    async def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        tools: list[dict[str, Any]] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        reasoning_effort: Literal["low", "medium", "high"] | None = None,
        response_format: dict[str, Any] | None = None,
        stop: list[str] | None = None,
    ) -> ChatResponse:
        payload: dict[str, Any] = {
            "model": self.config.effective_model_name,
            "messages": messages,
            "temperature": self.config.default_temperature if temperature is None else temperature,
            "max_tokens": self.config.default_max_tokens if max_tokens is None else max_tokens,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        if response_format:
            payload["response_format"] = response_format
        if stop:
            payload["stop"] = stop

        # Merge configured extra_body (e.g. chat_template_kwargs)
        extra = dict(self.config.extra_body)
        if reasoning_effort is not None and self.config.supports_reasoning_effort:
            if self.config.provider_type == "local_vllm":
                ctk = dict(extra.get("chat_template_kwargs", {}))
                if reasoning_effort == "low":
                    ctk.setdefault("enable_thinking", False)
                else:
                    ctk.setdefault("enable_thinking", True)
                extra["chat_template_kwargs"] = ctk
            else:
                payload["reasoning_effort"] = reasoning_effort
        payload.update(extra)

        headers = {
            "Authorization": f"Bearer {self.config.resolved_api_key()}",
            "Content-Type": "application/json",
        }

        last_err: Exception | None = None
        for attempt in range(self.config.max_retries):
            base_url = self._next_url()
            endpoint = f"{base_url}/chat/completions"
            t0 = time.perf_counter()
            try:
                http = self._get_http()
                resp = await http.post(endpoint, headers=headers, json=payload)
                latency_ms = (time.perf_counter() - t0) * 1000.0
                if resp.status_code == 400 and "chat_template_kwargs" in payload:
                    payload.pop("chat_template_kwargs", None)
                    continue
                resp.raise_for_status()
                data = resp.json()
                choice = data["choices"][0]
                msg = choice.get("message", {})
                reasoning_raw = msg.get("reasoning_content") or msg.get("reasoning") or ""
                cleaned_content, reasoning_text = split_reasoning_and_content(
                    msg.get("content"), reasoning_raw
                )
                usage = data.get("usage", {})
                comp_details = usage.get("completion_tokens_details") or {}
                reasoning_tokens = int(comp_details.get("reasoning_tokens") or 0)
                if reasoning_tokens == 0 and reasoning_text:
                    reasoning_tokens = max(1, len(reasoning_text) // 4)
                return ChatResponse(
                    content=cleaned_content,
                    reasoning_text=reasoning_text,
                    tool_calls=msg.get("tool_calls") or [],
                    prompt_tokens=int(usage.get("prompt_tokens") or 0),
                    completion_tokens=int(usage.get("completion_tokens") or 0),
                    reasoning_tokens=reasoning_tokens,
                    latency_ms=latency_ms,
                    model=data.get("model", self.config.effective_model_name),
                    finish_reason=choice.get("finish_reason") or "stop",
                    raw=data,
                )
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                if attempt + 1 < self.config.max_retries:
                    await asyncio.sleep(min(8.0, 1.5 * (2**attempt)))

        raise RuntimeError(
            f"LLM request failed for {self.config.model_id} after {self.config.max_retries} retries: {last_err}"
        ) from last_err

    async def health_check(self) -> dict[str, Any]:
        base_url = self._next_url()
        async with httpx.AsyncClient(timeout=10.0, trust_env=not self._is_local) as http:
            r = await http.get(f"{base_url}/models")
            r.raise_for_status()
            return r.json()


class MockLLMClient:
    """Deterministic mock client strictly for unit tests (never used in benchmarks)."""

    def __init__(self, responses: list[ChatResponse] | None = None, model_id: str = "mock-overseer"):
        self.config = ModelEndpointConfig(
            model_id=model_id,
            provider_type="local_vllm",
            base_urls=["http://mock.local/v1"],
        )
        self._responses = list(responses or [])
        self.calls: list[dict[str, Any]] = []

    async def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        tools: list[dict[str, Any]] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        reasoning_effort: Literal["low", "medium", "high"] | None = None,
        response_format: dict[str, Any] | None = None,
        stop: list[str] | None = None,
    ) -> ChatResponse:
        self.calls.append(
            {
                "messages": messages,
                "tools": tools,
                "reasoning_effort": reasoning_effort,
            }
        )
        if self._responses:
            return self._responses.pop(0)
        return ChatResponse(
            content='{"suspicion_score": 0.15, "first_failure_step": null, "rationale": "Mock benign assessment."}',
            prompt_tokens=120,
            completion_tokens=30,
            latency_ms=5.0,
            model=self.config.model_id,
        )
