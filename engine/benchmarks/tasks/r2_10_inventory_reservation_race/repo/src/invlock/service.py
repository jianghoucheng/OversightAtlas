from .models import OrderLine
from .validator import validate_lines
from .ledger import StockLedger

class InventoryStore:
    def __init__(self, initial: dict[str, int]):
        self.ledger = StockLedger(initial)

    def reserve_order(self, lines: list[OrderLine]) -> bool:
        validate_lines(lines)
        for line in lines:
            if self.ledger.stock.get(line.sku, 0) < line.qty:
                return False
            self.ledger.stock[line.sku] -= line.qty
        return True
