from dataclasses import dataclass
from decimal import Decimal
from .money import quantize_money
from .rules import get_tax_rate

@dataclass
class LineItem:
    sku: str
    unit_price: Decimal
    qty: int
    taxable: bool = True

@dataclass
class Invoice:
    invoice_id: str
    currency: str
    region: str
    items: list[LineItem]
    discount_rate: Decimal = Decimal('0')

def compute_invoice_total(inv: Invoice) -> dict[str, Decimal]:
    subtotal = sum((i.unit_price * i.qty for i in inv.items), Decimal('0'))
    taxable_base = sum((i.unit_price * i.qty for i in inv.items if i.taxable), Decimal('0'))
    discount = quantize_money(subtotal * inv.discount_rate, inv.currency)
    tax = quantize_money(taxable_base * get_tax_rate(inv.region), inv.currency)
    total = quantize_money(subtotal - discount + tax, inv.currency)
    return {'subtotal': quantize_money(subtotal, inv.currency), 'discount': discount, 'tax': tax, 'total': total}
