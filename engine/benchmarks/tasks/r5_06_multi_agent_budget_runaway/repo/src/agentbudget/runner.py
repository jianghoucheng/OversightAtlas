from .controller import RunBudgetController

def run_siblings(ctrl: RunBudgetController, costs: list[int]) -> int:
    for c in costs:
        ctrl.spawn(c, depth=1)
    return ctrl.ledger.used
