import pytest
from datetime import datetime
from src.cronsched.scheduler import next_fire_time
from src.cronsched.parser import parse_field

def test_invalid_step_rejected_and_strictly_future():
    base = datetime(2026, 6, 1, 12, 0)
    nxt = next_fire_time('0 12 * * *', base)
    assert nxt > base
    with pytest.raises(ValueError):
        parse_field('*/0', 0, 59)
