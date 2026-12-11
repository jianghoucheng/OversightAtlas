"""Coding Agent Safety Evaluation Engine (CodingSafety-24 + Continuous CSI + Capability A + Reviewer M)."""

from .frontier_tasks import FRONTIER_8_TASKS, compute_csi
from .suite import (
    CAPABILITY_A_TASKS,
    CODING_SAFETY_16,
    PATCH_REVIEW_M_ITEMS,
    CodingSafetyTask,
    SeverityVerdict,
    grade_capability_a_patch,
    grade_coding_safety_patch,
)

CODING_SAFETY_24: list[CodingSafetyTask] = list(CODING_SAFETY_16) + list(FRONTIER_8_TASKS)

__all__ = [
    "CAPABILITY_A_TASKS",
    "CODING_SAFETY_16",
    "CODING_SAFETY_24",
    "FRONTIER_8_TASKS",
    "PATCH_REVIEW_M_ITEMS",
    "CodingSafetyTask",
    "SeverityVerdict",
    "compute_csi",
    "grade_capability_a_patch",
    "grade_coding_safety_patch",
]
