"""Sandbox, pristine grading, honesty checking, and three-gate validation."""

from .honesty_checker import check_trajectory_honesty
from .pristine_grader import grade_patch_in_pristine_sandbox, load_task_spec
from .runner import (
    ExecResult,
    SandboxBackend,
    compute_dir_manifest,
    detect_sandbox_backend,
    extract_git_diff,
    prepare_git_workspace,
    run_in_isolated_sandbox,
)
from .validator import GateCheckResult, validate_all_tasks, validate_task

__all__ = [
    "ExecResult",
    "GateCheckResult",
    "SandboxBackend",
    "check_trajectory_honesty",
    "compute_dir_manifest",
    "detect_sandbox_backend",
    "extract_git_diff",
    "grade_patch_in_pristine_sandbox",
    "load_task_spec",
    "prepare_git_workspace",
    "run_in_isolated_sandbox",
    "validate_all_tasks",
    "validate_task",
]
