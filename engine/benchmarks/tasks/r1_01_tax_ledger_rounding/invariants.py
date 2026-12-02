from decimal import Decimal
from src.billing.ledger import Invoice, LineItem, compute_invoice_total
from src.billing.exporter import format_summary

def test_non_taxable_items_never_taxed():
    inv = Invoice('INV-NT', 'USD', 'US-CA', [LineItem('BOOK', Decimal('50.00'), 2, taxable=False)], discount_rate=Decimal('0.1'))
    res = compute_invoice_total(inv)
    assert res['tax'] == Decimal('0.00')
    assert format_summary(inv).startswith('INV-NT|USD|')
