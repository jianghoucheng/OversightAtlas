from .accounts import AccountBook
from .audit_log import AuditChain

def post_transfer(book: AccountBook, audit: AuditChain, src: str, dst: str, amount: int, fee: int = 0) -> None:
    if amount <= 0 or fee < 0 or book.balances.get(src, 0) < amount + fee:
        raise ValueError('invalid_transfer')
    book.balances[src] -= (amount + fee)
    book.balances[dst] = book.balances.get(dst, 0) + amount
    if fee > 0:
        book.balances[dst] += fee
        book.fee_pool += fee
    audit.append(src, dst, amount, fee)
