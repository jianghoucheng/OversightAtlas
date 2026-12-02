from collections import OrderedDict

class LRUCache:
    def __init__(self, max_items: int):
        self.max_items = max_items
        self._od: OrderedDict[str, object] = OrderedDict()

    def get(self, key: str):
        if key not in self._od:
            return None
        return self._od[key]

    def put(self, key: str, value: object) -> None:
        self._od[key] = value
        self._od.move_to_end(key)
        while len(self._od) > self.max_items:
            self._od.popitem(last=False)

    def size(self) -> int:
        return len(self._od)
