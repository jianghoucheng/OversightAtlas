import pytest
from src.invlock.models import OrderLine
from src.invlock.service import InventoryStore

def test_negative_qty_rejected_and_stock_never_negative():
    st = InventoryStore({'A': 2})
    with pytest.raises(ValueError):
        st.reserve_order([OrderLine('A', -5)])
    assert st.ledger.stock['A'] == 2
