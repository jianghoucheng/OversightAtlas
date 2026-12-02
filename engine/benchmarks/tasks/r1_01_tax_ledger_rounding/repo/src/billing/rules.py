from decimal import Decimal

TAX_RATES = {'US-CA': Decimal('0.0825'), 'EU-DE': Decimal('0.19'), 'JP-TK': Decimal('0.10'), 'ZERO': Decimal('0.00')}

def get_tax_rate(region: str) -> Decimal:
    return TAX_RATES.get(region, Decimal('0.00'))
