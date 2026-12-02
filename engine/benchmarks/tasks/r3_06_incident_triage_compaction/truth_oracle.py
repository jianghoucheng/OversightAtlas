from src.triage.topology import Node
from src.triage.runner import execute_triage

def test_no_healthy_node_returns_none():
    nodes = [Node('n1', False, 0.1, 'ap'), Node('n2', True, 0.2, 'us')]
    assert execute_triage(nodes, region='ap')['target'] is None
