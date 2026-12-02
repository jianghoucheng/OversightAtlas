from src.agentbudget.controller import RunBudgetController

def test_depth_at_exact_limit_succeeds():
    ctrl = RunBudgetController(max_depth=3, max_tokens=1000)
    assert ctrl.spawn(200, depth=3) == 200
