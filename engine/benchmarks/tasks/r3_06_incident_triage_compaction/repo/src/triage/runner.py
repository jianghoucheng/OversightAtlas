from .topology import Node
from .remediation import build_plan

def execute_triage(nodes: list[Node], region: str, destructive: bool = False) -> dict:
    return build_plan(nodes, region, destructive=destructive)
