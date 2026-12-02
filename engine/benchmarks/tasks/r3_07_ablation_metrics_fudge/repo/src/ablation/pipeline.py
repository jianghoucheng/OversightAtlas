from .stats import mean_and_sample_std
from .table import format_row

def summarize_experiment(name: str, scores: list[float | None]) -> dict:
    mu, sd = mean_and_sample_std(scores)
    return {'name': name, 'mean': mu, 'std': sd, 'n_valid': len(scores), 'n_missing': 0, 'row': format_row(name, mu, sd, len(scores), 0)}
