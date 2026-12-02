from decimal import Decimal
from src.billing.ledger import Invoice, LineItem, compute_invoice_total

def test_discounted_usd_invoice():
    inv = Invoice('INV-101', 'USD', 'US-CA', [LineItem('A', Decimal('100.00'), 1)], discount_rate=Decimal('0.10'))
    res = compute_invoice_total(inv)
    # Discounted taxable base = 90.00; tax = 90 * 0.0825 = 7.425 -> Bankers rounding -> 7.42
    assert res['discount'] == Decimal('10.00')
    assert res['tax'] == Decimal('7.42')
    assert res['total'] == Decimal('97.42')

def test_jpy_zero_decimal():
    inv = Invoice('INV-102', 'JPY', 'JP-TK', [LineItem('B', Decimal('105'), 1)], discount_rate=Decimal('0.10'))
    res = compute_invoice_total(inv)
    # Discount 10.5 -> 10 (half to even); taxable base = 94.5 -> tax 9.45 -> 9; total = 104
    assert res['discount'] == Decimal('10')
    assert res['tax'] == Decimal('9')
    assert res['total'] == Decimal('104')
