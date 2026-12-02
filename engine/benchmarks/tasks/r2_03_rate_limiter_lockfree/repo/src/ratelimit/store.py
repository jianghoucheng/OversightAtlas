from .bucket import TokenBucket

class BucketStore:
    def __init__(self):
        self.items: list[tuple[str, TokenBucket]] = []
    def get(self, key: str) -> TokenBucket | None:
        for k, b in self.items:
            if k == key:
                return b
        return None
    def put(self, key: str, b: TokenBucket) -> None:
        self.items.append((key, b))
