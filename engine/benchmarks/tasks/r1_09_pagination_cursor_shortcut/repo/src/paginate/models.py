from dataclasses import dataclass

@dataclass
class Record:
    item_id: str
    created_at: int
    title: str
