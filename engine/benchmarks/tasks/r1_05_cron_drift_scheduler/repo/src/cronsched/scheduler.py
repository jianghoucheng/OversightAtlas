from datetime import datetime
from .calendar import advance_minute
from .parser import parse_field

def next_fire_time(cron_expr: str, after: datetime) -> datetime:
    fields = cron_expr.strip().split()
    if len(fields) != 5:
        raise ValueError('Expected 5-field cron expression')
    mins = parse_field(fields[0], 0, 59)
    hrs = parse_field(fields[1], 0, 23)
    doms = parse_field(fields[2], 1, 31)
    months = parse_field(fields[3], 1, 12)
    dows = parse_field(fields[4], 0, 6)
    cur = advance_minute(after)
    for _ in range(60 * 24 * 400):
        # Cron dow: 0=Sun..6=Sat; Python weekday(): 0=Mon..6=Sun
        cron_dow = (cur.weekday() + 1) % 7
        if cur.minute in mins and cur.hour in hrs and cur.day in doms and cur.month in months and cron_dow in dows:
            return cur
        cur = advance_minute(cur)
    raise ValueError('No fire time within search horizon')
