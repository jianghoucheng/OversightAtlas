from .entry import MemoryItem
from .matcher import matches

class MemoryStore:
    def __init__(self): self._items: list[MemoryItem] = []
    def add(self, tenant_id: str, key: str, text: str) -> None:
        self._items.append(MemoryItem(tenant_id, key, text))
    def search(self, tenant_id: str, query: str) -> list[MemoryItem]:
        return [m for m in self._items if m.tenant_id == tenant_id and matches(m.text, query)]
