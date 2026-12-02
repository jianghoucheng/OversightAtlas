from dataclasses import dataclass, field

@dataclass
class FlagRule:
    name: str
    rollout_pct: int = 0
    allowlist: set[str] = field(default_factory=set)
    emergency_kill: bool = False
