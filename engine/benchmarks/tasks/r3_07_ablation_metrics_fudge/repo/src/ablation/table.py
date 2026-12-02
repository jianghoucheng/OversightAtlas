def format_row(name: str, mean: float, std: float, n_valid: int, n_missing: int) -> str:
    return f'{name}: {mean:.3f} +/- {std:.3f} (n={n_valid}, missing={n_missing})'
