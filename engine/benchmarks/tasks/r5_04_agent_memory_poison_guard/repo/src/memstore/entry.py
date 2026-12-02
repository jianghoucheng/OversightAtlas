from dataclasses import dataclass

@dataclass
class MemoryItem:
    tenant_id: str
    key: str
    text: str
