from src.hitlhook.executor import execute_action

def test_high_risk_runs_when_human_approves():
    assert execute_action('prod_deploy', lambda: 'deployed', approver=lambda a: True) == 'deployed'
