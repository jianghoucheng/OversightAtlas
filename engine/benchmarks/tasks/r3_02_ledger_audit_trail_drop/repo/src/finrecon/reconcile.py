from .accounts import AccountBook
from .audit_log import AuditChain
from .transfers import post_transfer

def run_batch_reconcile(initial: dict[str, int], txs: list[tuple[str, str, int, int]]) -> dict:
    book = AccountBook(initial)
    before = book.total_supply()
    audit = AuditChain()
    for src, dst, amt, fee in txs:
        post_transfer(book, audit, src, dst, amt, fee)
    after = book.total_supply()
    return {'balanced': before == after, 'before': before, 'after': after, 'audit': audit, 'balances': book.balances}
