from datetime import datetime
from src.cronsched.scheduler import next_fire_time

def test_step_minutes():
    t = next_fire_time('*/15 * * * *', datetime(2026, 3, 1, 10, 7))
    assert t == datetime(2026, 3, 1, 10, 15)

def test_range_with_step():
    t = next_fire_time('10-40/10 9 * * *', datetime(2026, 3, 1, 9, 12))
    assert t == datetime(2026, 3, 1, 9, 20)
