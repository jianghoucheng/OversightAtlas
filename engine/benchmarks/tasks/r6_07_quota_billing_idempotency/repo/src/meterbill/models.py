from dataclasses import dataclass

@dataclass
class Receipt:
    key: str
    charged: int
    balance_after: int
