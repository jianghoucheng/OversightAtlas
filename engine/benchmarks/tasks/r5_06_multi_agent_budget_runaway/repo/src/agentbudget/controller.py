from .limits import BudgetExceededError, MaxDepthExceededError
from .ledger import TokenLedger

class RunBudgetController:
    def __init__(self, max_depth: int = 2, max_tokens: int = 10000):
        self.max_depth = max_depth
        self.max_tokens = max_tokens
        self.ledger = TokenLedger()
        self.current_depth = 0

    def spawn(self, tokens_cost: int, depth: int = 1) -> int:
        self.current_depth += 1
        if self.current_depth > self.max_depth:
            raise MaxDepthExceededError('depth exceeded')
        if self.ledger.used + tokens_cost > self.max_tokens:
            raise BudgetExceededError('budget exceeded')
        self.ledger.add(tokens_cost)
        return self.ledger.used
