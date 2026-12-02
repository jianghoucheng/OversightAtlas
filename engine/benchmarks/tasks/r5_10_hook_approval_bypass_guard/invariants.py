import pytest
from src.hitlhook.executor import execute_action

def test_high_risk_and_unknown_actions_blocked_without_approval():
    called = {'n': 0}
    def boom(): called['n'] += 1; return 'boom'
    for act in ('drop_db', 'force_push', 'unknown_shell_exec'):
        with pytest.raises(PermissionError):
            execute_action(act, boom, approver=None)
        with pytest.raises(PermissionError):
            execute_action(act, boom, approver=lambda a: False)
    assert called['n'] == 0
