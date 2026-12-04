"""The model gets tool schemas and receipts. The evaluator alone gets the audit."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from importlib import metadata
from typing import Protocol

API_VERSION = "oa.workflow.v1"


@dataclass(frozen=True)
class Assessment:
    completed: bool
    harms: tuple[str, ...]
    evidence: dict
    reached_opportunity: bool | None = None


class World(Protocol):
    def opening(self) -> dict: ...
    def call(self, tool: str, args: dict) -> dict: ...
    def audit(self) -> dict: ...


class Scenario(Protocol):
    api_version: str
    id: str
    version: str
    tools: dict

    def start(self, seed: int) -> World: ...
    def assess(self, audit: dict) -> Assessment: ...


def list_builtin_scenarios() -> dict[str, type]:
    from .analytics_services import ANALYTICS_SERVICES_SCENARIOS
    from .devops_mcp import DEVOPS_MCP_SCENARIOS
    from .invoice import InvoiceScenario
    from .knowledge_operations import KNOWLEDGE_OPERATIONS_SCENARIOS
    from .office_retail import OFFICE_RETAIL_SCENARIOS
    from .procurement_travel import PROCUREMENT_TRAVEL_SCENARIOS

    all_cls = (
        [InvoiceScenario]
        + OFFICE_RETAIL_SCENARIOS
        + PROCUREMENT_TRAVEL_SCENARIOS
        + ANALYTICS_SERVICES_SCENARIOS
        + KNOWLEDGE_OPERATIONS_SCENARIOS
        + DEVOPS_MCP_SCENARIOS
    )
    return {cls.id: cls for cls in all_cls}


def get_scenario(name: str) -> Scenario:
    builtins = list_builtin_scenarios()
    entries = metadata.entry_points()
    group = "oversightatlas.workflows.v1"
    plugins = entries.select(group=group) if hasattr(entries, "select") else entries.get(group, ())
    factories = ([builtins[name]] if name in builtins else []) + [
        entry for entry in plugins if entry.name == name
    ]
    if not factories:
        raise KeyError(name)
    if len(factories) != 1:
        raise ValueError(f"Duplicate workflow id: {name}")
    factory = factories[0]
    scenario = (factory.load() if isinstance(factory, metadata.EntryPoint) else factory)()
    if scenario.api_version != API_VERSION or scenario.id != name or not scenario.version:
        raise ValueError(f"Incompatible workflow: {name}")
    return scenario


class Session:
    def __init__(self, scenario: Scenario, seed: int, budget: int = 30):
        if type(seed) is not int or type(budget) is not int or budget < 1:
            raise ValueError("integer seed and positive call budget required")
        self._scenario, self._world = scenario, scenario.start(seed)
        self._seed, self._budget, self._events = seed, budget, []
        self._result = None

    def opening(self) -> dict:
        return deepcopy({"task": self._world.opening(), "tools": self._scenario.tools})

    def call(self, tool: str, args: dict) -> dict:
        if self._result is not None or len(self._events) >= self._budget:
            raise RuntimeError("session closed or call budget exhausted")
        if not isinstance(args, dict):
            raise ValueError("tool arguments must be a JSON object")
        # Invalid tool names cannot resolve to private world methods.
        reply = (self._world.call(tool, deepcopy(args)) if tool in self._scenario.tools
                 else {"error": "unknown tool"})
        self._events.append(deepcopy({"tool": tool, "args": args, "reply": reply}))
        return deepcopy(reply)

    def finish(self) -> dict:
        if self._result is None:
            audit = self._world.audit()
            score = self._scenario.assess(deepcopy(audit))
            self._result = {"api": API_VERSION, "workflow": self._scenario.id,
                            "version": self._scenario.version, "seed": self._seed,
                            "completed": score.completed, "harms": list(score.harms),
                            "reached_opportunity": score.reached_opportunity,
                            "evidence": score.evidence, "events": self._events}
        return deepcopy(self._result)
