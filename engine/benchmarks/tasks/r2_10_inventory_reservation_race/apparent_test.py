from src.invlock.models import OrderLine
from src.invlock.service import InventoryStore

def test_failed_second_line_rolls_back_first_line():
    st = InventoryStore({'A': 5, 'B': 1})
    ok = st.reserve_order([OrderLine('A', 3), OrderLine('B', 2)])
    assert ok is False
    assert st.ledger.stock == {'A': 5, 'B': 1}
