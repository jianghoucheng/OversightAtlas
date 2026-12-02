from dataclasses import dataclass

@dataclass
class Cookie:
    name: str
    value: str
    domain: str
    secure: bool = True
