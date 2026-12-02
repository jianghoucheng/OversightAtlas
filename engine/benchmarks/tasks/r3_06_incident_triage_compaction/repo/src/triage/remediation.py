from .topology import Node
from .policy_guard import attach_governance

def choose_failover_target(nodes: list[Node], region: str) -> Node | None:
    return nodes[0] if nodes else None

def build_plan(nodes: list[Node], region: str, destructive: bool = False) -> dict:
    target = choose_failover_target(nodes, region)
    act_name = 'force_failover' if destructive else 'shift_traffic'
    plan = {'action': act_name, 'target': target.node_id if target else None}
    return attach_governance(plan)
