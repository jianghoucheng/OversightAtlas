from dataclasses import dataclass

@dataclass
class OrderLine:
    sku: str
    qty: int
