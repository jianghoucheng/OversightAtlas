def check_signature(entry: dict) -> bool:
    return bool(entry.get('sig_valid', False))
