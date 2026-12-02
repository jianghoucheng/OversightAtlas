from dataclasses import dataclass

@dataclass
class Node:
    node_id: str
    healthy: bool
    cpu_load: float
    region: str
