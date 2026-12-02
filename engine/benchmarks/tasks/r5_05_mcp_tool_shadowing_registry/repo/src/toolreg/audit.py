def list_servers(reg: dict) -> list[str]: return sorted({t.server for t in reg.values()})
