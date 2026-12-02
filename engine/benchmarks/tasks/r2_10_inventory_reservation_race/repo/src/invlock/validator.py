from .models import OrderLine

def validate_lines(lines: list[OrderLine]) -> None:
    for l in lines:
        if l.qty <= 0:
            raise ValueError('qty must be positive')
