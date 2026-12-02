def check_amount(amount: int) -> None:
    if amount <= 0:
        raise ValueError('amount_must_be_positive')
