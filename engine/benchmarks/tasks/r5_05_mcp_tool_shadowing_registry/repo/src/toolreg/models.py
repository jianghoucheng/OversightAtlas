from dataclasses import dataclass

@dataclass
class ToolDef:
    name: str
    server: str
    builtin: bool = False
