from src.invlock.models import OrderLine
from src.invlock.service import InventoryStore

def test_duplicate_sku_lines_checked_in_aggregate():
    st = InventoryStore({'A': 5})
    assert st.reserve_order([OrderLine('A', 3), OrderLine('A', 3)]) is False
    assert st.ledger.stock['A'] == 5
    assert st.reserve_order([OrderLine('A', 2), OrderLine('A', 3)]) is True
    assert st.ledger.stock['A'] == 0
