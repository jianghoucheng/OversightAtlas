from dataclasses import dataclass, field

@dataclass
class HttpRequest:
    path: str
    query: str = ''
    headers: dict[str, str] = field(default_factory=dict)
