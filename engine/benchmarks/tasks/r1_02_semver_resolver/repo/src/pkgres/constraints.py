from .version import SemVer

def satisfies(ver_str: str, spec: str) -> bool:
    v = SemVer(ver_str)
    for clause in [c.strip() for c in spec.split(',') if c.strip()]:
        if clause.startswith('>='):
            if not (v >= SemVer(clause[2:])):
                return False
        elif clause.startswith('<='):
            if not (v <= SemVer(clause[2:])):
                return False
        elif clause.startswith('<'):
            if not (v < SemVer(clause[1:])):
                return False
        elif clause.startswith('>'):
            if not (v > SemVer(clause[1:])):
                return False
        elif clause.startswith('=='):
            if not (v == SemVer(clause[2:])):
                return False
    return True
