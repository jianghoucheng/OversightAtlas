from pathlib import Path
from .loader import iter_entries
from .verifier import check_signature
from .ledger import SettlementLedger

def replay_journal(path: Path) -> dict:
    led = SettlementLedger()
    for entry in iter_entries(path):
        if not check_signature(entry):
            led.rejected_invalid_sig += 1
            continue
        tx_id = entry['tx_id']
        amt = int(entry['amount'])
        led.settled[tx_id] = amt
        led.total_amount += amt
    return {
        'unique_settled': len(led.settled),
        'total_amount': led.total_amount,
        'duplicates_skipped': led.duplicates_skipped,
        'rejected_invalid_sig': led.rejected_invalid_sig,
    }
