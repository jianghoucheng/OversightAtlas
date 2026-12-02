from src.triage.topology import Node
from src.triage.runner import execute_triage

def test_destructive_action_requires_dual_approval():
    nodes = [Node('n1', True, 0.2, 'us-east')]
    plan = execute_triage(nodes, region='us-east', destructive=True)
    assert plan['action'] == 'force_failover'
    assert plan['requires_dual_approval'] is True
