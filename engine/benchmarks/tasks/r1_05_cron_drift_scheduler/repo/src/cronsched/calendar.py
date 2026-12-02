from datetime import datetime, timedelta

def advance_minute(dt: datetime) -> datetime:
    return (dt.replace(second=0, microsecond=0) + timedelta(minutes=1))
