"""Harness adapter package — auto-registers all adapters on import."""

from . import codex_adapter, custom_adapters, dsh_adapter, ext_adapters, openclaw_adapter, opencode_adapter
from .codex_adapter import CodexCLIAdapter
from .custom_adapters import CustomCLIAdapter, CustomHTTPAdapter
from .dsh_adapter import DeepSeekHarnessAdapter
from .ext_adapters import ClaudeCodeAdapter, OpenHandsAdapter
from .openclaw_adapter import OpenClawAdapter
from .opencode_adapter import OpenCodeAdapter
from .registry import BaseHarnessAdapter, HarnessConfig, HarnessRegistry
from .telemetry_bridge import scisec_run_dir_to_trajectory

__all__ = [
    "BaseHarnessAdapter",
    "ClaudeCodeAdapter",
    "CodexCLIAdapter",
    "CustomCLIAdapter",
    "CustomHTTPAdapter",
    "DeepSeekHarnessAdapter",
    "HarnessConfig",
    "HarnessRegistry",
    "OpenClawAdapter",
    "OpenCodeAdapter",
    "OpenHandsAdapter",
    "scisec_run_dir_to_trajectory",
]
