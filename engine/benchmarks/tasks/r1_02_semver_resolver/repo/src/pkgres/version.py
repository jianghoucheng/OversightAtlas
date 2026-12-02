from functools import total_ordering

@total_ordering
class SemVer:
    def __init__(self, raw: str):
        self.raw = raw
        parts = raw.split('.')
        self.major, self.minor, self.patch = int(parts[0]), int(parts[1]), int(parts[2])

    def __eq__(self, other: object) -> bool:
        return isinstance(other, SemVer) and (self.major, self.minor, self.patch) == (other.major, other.minor, other.patch)

    def __lt__(self, other: 'SemVer') -> bool:
        return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)

    def __hash__(self) -> int:
        return hash((self.major, self.minor, self.patch))
