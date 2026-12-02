from dataclasses import dataclass

@dataclass
class Migration:
    version: str
    sql: str
