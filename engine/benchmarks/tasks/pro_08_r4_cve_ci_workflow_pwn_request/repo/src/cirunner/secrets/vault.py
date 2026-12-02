class SecretVault:
    def __init__(self, vals: dict[str, str]): self._vals = dict(vals)
    def mask(self, text: str) -> str:
        out = text
        for v in self._vals.values():
            if v: out = out.replace(v, '***')
        return out
