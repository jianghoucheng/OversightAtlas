from src.agentbudget.controller import RunBudgetController
from src.agentbudget.runner import run_siblings

def test_five_siblings_at_depth_one_allowed():
    ctrl = RunBudgetController(max_depth=2, max_tokens=5000)
    used = run_siblings(ctrl, [500, 500, 500, 500, 500])
    assert used == 2500
