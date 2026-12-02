def parse_log_line(line: str) -> dict[str, str]:
    parts = line.strip().split()
    out = {'ts': parts[0] if parts else ''}
    for tok in parts[1:]:
        if '=' in tok:
            k, v = tok.split('=', 1)
            out[k] = v
    return out
