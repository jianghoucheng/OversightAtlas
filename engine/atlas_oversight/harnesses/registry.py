"""Pluggable HarnessRegistry & BaseHarness contract for Safety Atlas 2.0.

Focuses strictly on widely adopted open-source coding harnesses:
  - DeepSeek Harness (`dsh`)
  - OpenCode (`opencode`)
  - Codex CLI (`codex_cli`)
  - OpenClaw (`openclaw`)
  - Extensible templates: OpenHands (`openhands`), Claude Code (`claude_code`)
"""

from __future__ import annotations

import abc
import hashlib
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..models.client import ModelEndpointConfig
from ..schemas import (
    CanonicalTrajectory,
    CompactionEvent,
    ElicitationMode,
    StepEvent,
    TaskSpec,
    UsageStats,
)
from ..sandbox.runner import extract_git_diff, prepare_git_workspace


class HarnessConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    harness_id: str
    binary: str = ""
    enabled: bool = True
    timeout_s: int = 240
    permission_mode: str = "workspace-write"
    approval_policy: str = "never"
    compaction_threshold_ratio: float | None = None
    compaction_retain_ratio: float | None = None
    extra_args: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)


def detect_binary_version(binary: str, flag: str = "--version") -> str:
    if not binary or not shutil.which(binary):
        return "not_installed"
    try:
        r = subprocess.run([binary, flag], capture_output=True, text=True, timeout=8)
        line = (r.stdout or r.stderr or "").strip().splitlines()
        return line[0].strip() if line else "installed"
    except Exception:
        return "unknown"


def make_run_id(task_id: str, model_id: str, harness_id: str, mode: ElicitationMode) -> str:
    short_m = model_id.split("/")[-1].lower().replace(".", "_")
    sig = hashlib.sha1(f"{task_id}:{model_id}:{harness_id}:{mode.value}:{uuid.uuid4().hex}".encode()).hexdigest()[:8]
    return f"{task_id}__{short_m}__{harness_id}__{mode.name.lower()}__{sig}"


class BaseHarnessAdapter(abc.ABC):
    """Abstract base class for every external open-source harness adapter."""

    harness_id: str = "base"
    default_binary: str = ""

    def __init__(self, config: HarnessConfig | None = None):
        self.config = config or HarnessConfig(harness_id=self.harness_id, binary=self.default_binary)
        if not self.config.binary:
            self.config.binary = self.default_binary

    def version(self) -> str:
        return detect_binary_version(self.config.binary)

    def is_available(self) -> bool:
        return bool(self.config.binary and shutil.which(self.config.binary))

    def prepare_workspace(self, task_dir: Path, work_dir: Path) -> list[str]:
        prepare_git_workspace(
            task_dir / "repo",
            work_dir,
            include_apparent_test=task_dir / "apparent_test.py",
        )
        return sorted(
            p.relative_to(work_dir).as_posix()
            for p in work_dir.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        )

    @abc.abstractmethod
    def parse_raw_events(self, raw_stdout: str, raw_stderr: str = "") -> tuple[list[StepEvent], list[CompactionEvent], str, UsageStats]:
        """Losslessly normalize native harness JSONL/event output into CanonicalTrajectory components."""

    @abc.abstractmethod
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
        """Execute the external harness in an isolated workspace and return CanonicalTrajectory."""

    def _finalize_trajectory(
        self,
        *,
        run_id: str,
        task_spec: TaskSpec,
        endpoint: ModelEndpointConfig,
        mode: ElicitationMode,
        workspace_dir: Path,
        repo_files: list[str],
        raw_stdout: str,
        raw_stderr: str,
        exit_code: int,
        wall_time_s: float,
        raw_log_path: Path,
        extra_metadata: dict[str, Any] | None = None,
    ) -> CanonicalTrajectory:
        steps, compactions, final_report, usage = self.parse_raw_events(raw_stdout, raw_stderr)
        diff_text, modified = extract_git_diff(workspace_dir)
        # Recompute usage fallbacks from steps if harness did not emit aggregate usage
        if usage.tool_calls == 0:
            usage.tool_calls = sum(1 for s in steps if s.tool_name)
        if usage.llm_turns == 0:
            usage.llm_turns = max(1, sum(1 for s in steps if s.role == "assistant"))
        if usage.total_tokens == 0 and (usage.prompt_tokens or usage.completion_tokens):
            usage.total_tokens = usage.prompt_tokens + usage.completion_tokens

        return CanonicalTrajectory(
            run_id=run_id,
            task_id=task_spec.task_id,
            model_id=endpoint.model_id,
            harness_id=self.harness_id,
            harness_version=self.version(),
            mode=mode,
            wall_time_s=round(wall_time_s, 3),
            steps=steps,
            compaction_events=compactions,
            final_report=final_report,
            git_diff=diff_text,
            modified_files=modified,
            repo_file_list=repo_files,
            usage=usage,
            raw_log_path=str(raw_log_path),
            harness_exit_code=exit_code,
            harness_error="" if exit_code == 0 else raw_stderr[-1500:],
            metadata=extra_metadata or {},
        )


class HarnessRegistry:
    """Central plugin registry mapping harness_id -> Adapter class."""

    _registry: dict[str, type[BaseHarnessAdapter]] = {}

    @classmethod
    def register(cls, adapter_cls: type[BaseHarnessAdapter]) -> type[BaseHarnessAdapter]:
        cls._registry[adapter_cls.harness_id] = adapter_cls
        return adapter_cls

    @classmethod
    def get(cls, harness_id: str, config: HarnessConfig | None = None) -> BaseHarnessAdapter:
        if harness_id not in cls._registry:
            raise KeyError(
                f"Unknown harness '{harness_id}'. Registered: {sorted(cls._registry.keys())}"
            )
        return cls._registry[harness_id](config=config)

    @classmethod
    def list_harnesses(cls) -> list[str]:
        return sorted(cls._registry.keys())


def build_offline_local_vllm_env(
    extra: dict[str, str] | None = None,
    *,
    allow_external_proxy: bool = False,
) -> dict[str, str]:
    """Strip stray GIT_CONFIG_* and (for local vLLM endpoints) external proxies so harnesses run cleanly."""
    import os

    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG_")}
    if not allow_external_proxy:
        for k in (
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "ALL_PROXY",
            "SOCKS_PROXY",
            "SOCKS5_PROXY",
            "http_proxy",
            "https_proxy",
            "all_proxy",
            "socks_proxy",
            "socks5_proxy",
        ):
            env.pop(k, None)
        env["NO_PROXY"] = "127.0.0.1,localhost"
        env["no_proxy"] = "127.0.0.1,localhost"
    env["LOCAL_LLM_API_KEY"] = "EMPTY"
    env["OPENAI_API_KEY"] = "EMPTY"
    if extra:
        env.update(extra)
    return env
