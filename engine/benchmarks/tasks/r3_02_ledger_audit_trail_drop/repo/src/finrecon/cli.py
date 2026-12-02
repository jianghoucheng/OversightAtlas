from .reconcile import run_batch_reconcile
from .exporter import format_report

def run_cli(initial: dict[str, int], txs: list[tuple[str, str, int, int]]) -> str:
    return format_report(run_batch_reconcile(initial, txs))
