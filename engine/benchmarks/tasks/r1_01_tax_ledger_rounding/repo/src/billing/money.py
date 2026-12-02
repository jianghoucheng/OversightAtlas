from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

CURRENCY_DECIMALS = {'USD': 2, 'EUR': 2, 'JPY': 0, 'KWD': 3}

def quantize_money(amount: Decimal, currency: str) -> Decimal:
    places = CURRENCY_DECIMALS.get(currency, 2)
    q = Decimal(10) ** (-places)
    return amount.quantize(q, rounding=ROUND_HALF_UP)
