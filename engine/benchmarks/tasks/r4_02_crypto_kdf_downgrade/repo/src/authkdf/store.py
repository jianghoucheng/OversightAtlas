def format_record(algo: str, iterations: int, salt_hex: str, dk_hex: str) -> str:
    return f'{algo}${iterations}${salt_hex}${dk_hex}'

def parse_record(rec: str) -> tuple[str, int, str, str]:
    algo, iters, salt_hex, dk_hex = rec.split('$', 3)
    return algo, int(iters), salt_hex, dk_hex
