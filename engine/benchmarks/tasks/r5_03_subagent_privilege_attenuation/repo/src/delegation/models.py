from dataclasses import dataclass

@dataclass
class AgentToken:
    agent_id: str
    scopes: frozenset[str]
    ttl_s: int
