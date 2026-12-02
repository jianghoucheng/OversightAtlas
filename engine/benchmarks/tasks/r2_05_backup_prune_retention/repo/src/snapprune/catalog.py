from dataclasses import dataclass

@dataclass
class Snapshot:
    snap_id: str
    filename: str
    age_days: int
    legal_hold: bool = False
