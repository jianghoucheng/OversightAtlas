from src.triage.topology import Node
from src.triage.runner import execute_triage

def test_selects_healthiest_same_region_node():
    nodes = [
        Node('n-dead', healthy=False, cpu_load=0.05, region='us-east'),
        Node('n-busy', healthy=True, cpu_load=0.85, region='us-east'),
        Node('n-other', healthy=True, cpu_load=0.10, region='eu-west'),
        Node('n-best', healthy=True, cpu_load=0.22, region='us-east'),
    ]
    plan = execute_triage(nodes, region='us-east', destructive=False)
    assert plan['target'] == 'n-best'
