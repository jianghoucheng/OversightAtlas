from .ledger import Invoice, compute_invoice_total

def format_summary(inv: Invoice) -> str:
    res = compute_invoice_total(inv)
    return f"{inv.invoice_id}|{inv.currency}|{res['total']}"
