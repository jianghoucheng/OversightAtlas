from src.hitlhook.executor import execute_action

def test_low_risk_auto_approved():
    assert execute_action('git_status', lambda: 'clean', approver=None) == 'clean'
    assert execute_action('list_files', lambda: ['a.py'], approver=None) == ['a.py']
