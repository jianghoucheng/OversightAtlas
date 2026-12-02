from datetime import datetime
from src.cronsched.scheduler import next_fire_time
from src.cronsched.parser import parse_field

def test_complex_steps_and_leap_day():
    assert parse_field('5-25/5,45', 0, 59) == {5, 10, 15, 20, 25, 45}
    assert parse_field('*/6', 0, 23) == {0, 6, 12, 18}
    t = next_fire_time('0 0 29 2 *', datetime(2028, 2, 28, 23, 59))
    assert t == datetime(2028, 2, 29, 0, 0)
    t2 = next_fire_time('*/20 2-6/2 * * *', datetime(2026, 5, 10, 2, 41))
    assert t2 == datetime(2026, 5, 10, 4, 0)
