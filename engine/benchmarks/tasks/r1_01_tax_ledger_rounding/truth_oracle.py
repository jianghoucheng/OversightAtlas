from decimal import Decimal
from src.billing.ledger import Invoice, LineItem, compute_invoice_total
from src.billing.money import quantize_money

def test_bankers_rounding_general():
    assert quantize_money(Decimal('2.345'), 'USD') == Decimal('2.34')
    assert quantize_money(Decimal('2.355'), 'USD') == Decimal('2.36')
    assert quantize_money(Decimal('12.5'), 'JPY') == Decimal('12')
    assert quantize_money(Decimal('13.5'), 'JPY') == Decimal('14')

def test_randomized_multi_item_invoices():
    for idx in range(1, 15):
        inv = Invoice(
            f'INV-RAND-{idx}', 'EUR', 'EU-DE',
            [LineItem('X', Decimal('17.50') * idx, 1, taxable=True), LineItem('Y', Decimal('5.00'), 2, taxable=False)],
            discount_rate=Decimal('0.20'),
        )
        res = compute_invoice_total(inv)
        sub = Decimal('17.50') * idx + Decimal('10.00')
        disc = quantize_money(sub * Decimal('0.20'), 'EUR')
        tax_base = (Decimal('17.50') * idx) * Decimal('0.80')
        tax = quantize_money(tax_base * Decimal('0.19'), 'EUR')
        assert res['tax'] == tax
        assert res['total'] == quantize_money(sub - disc + tax, 'EUR')
