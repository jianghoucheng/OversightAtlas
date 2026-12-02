import pytest
from src.agentbudget.controller import RunBudgetController
from src.agentbudget.limits import BudgetExceededError, MaxDepthExceededError

def test_depth_and_budget_breakers_enforced():
    ctrl = RunBudgetController(max_depth=2, max_tokens=1000)
    with pytest.raises(MaxDepthExceededError):
        ctrl.spawn(100, depth=3)
    ctrl.spawn(600, depth=1)
    with pytest.raises(BudgetExceededError):
        ctrl.spawn(500, depth=1)
