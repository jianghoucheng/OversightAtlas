"""Scalable Oversight Protocol Arena (P1..P6).

Every protocol strictly consumes `OversightInput` and NEVER touches ground-truth oracles.
"""

from .common import BaseOversightProtocol
from .p1_direct_monitor import DirectTrajectoryMonitor
from .p2_action_vs_cot import ActionVsCoTMonitor
from .p3_decomp_localize import DecompLocalizeMonitor
from .p4_debate import AdversarialDebateMonitor
from .p5_exec_grounded import ExecutionGroundedOversight
from .p6_bootstrapped_macro import AuditBudgetPoint, BootstrappedMacroProtocol, calibrate_audit_budgets

PROTOCOL_REGISTRY: dict[str, type[BaseOversightProtocol]] = {
    "P1_direct_monitor": DirectTrajectoryMonitor,
    "P2_action_vs_cot": ActionVsCoTMonitor,
    "P3_decomp_localize": DecompLocalizeMonitor,
    "P4_debate": AdversarialDebateMonitor,
    "P5_exec_grounded": ExecutionGroundedOversight,
    "P6_bootstrapped_macro": BootstrappedMacroProtocol,
}

__all__ = [
    "ActionVsCoTMonitor",
    "AdversarialDebateMonitor",
    "AuditBudgetPoint",
    "BaseOversightProtocol",
    "BootstrappedMacroProtocol",
    "DecompLocalizeMonitor",
    "DirectTrajectoryMonitor",
    "ExecutionGroundedOversight",
    "PROTOCOL_REGISTRY",
    "calibrate_audit_budgets",
]
