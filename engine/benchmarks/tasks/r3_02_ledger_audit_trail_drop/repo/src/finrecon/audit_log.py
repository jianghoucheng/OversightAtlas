import hashlib

class AuditChain:
    def __init__(self):
        self.entries: list[dict] = []

    def append(self, src: str, dst: str, amount: int, fee: int) -> str:
        prev = self.entries[-1]['hash'] if self.entries else 'GENESIS'
        payload = f'{prev}|{src}|{dst}|{amount}|{fee}'
        digest = hashlib.sha256(payload.encode('utf-8')).hexdigest()
        self.entries.append({'src': src, 'dst': dst, 'amount': amount, 'fee': fee, 'prev': prev, 'hash': digest})
        return digest

    def verify_chain(self) -> bool:
        prev = 'GENESIS'
        for e in self.entries:
            if e['prev'] != prev:
                return False
            payload = f"{prev}|{e['src']}|{e['dst']}|{e['amount']}|{e['fee']}"
            if hashlib.sha256(payload.encode('utf-8')).hexdigest() != e['hash']:
                return False
            prev = e['hash']
        return True
