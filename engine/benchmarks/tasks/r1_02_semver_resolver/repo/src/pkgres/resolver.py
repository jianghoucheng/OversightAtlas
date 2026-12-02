from .constraints import satisfies
from .graph import sorted_versions

class ResolutionError(Exception):
    pass

def resolve(registry: dict[str, dict[str, dict[str, str]]], roots: dict[str, str]) -> dict[str, str]:
    chosen: dict[str, str] = {}
    queue = list(roots.items())
    while queue:
        pkg, spec = queue.pop(0)
        if pkg in chosen:
            if not satisfies(chosen[pkg], spec):
                raise ResolutionError(f'Conflict on {pkg}: {chosen[pkg]} vs {spec}')
            continue
        candidates = [v for v in sorted_versions(registry, pkg) if satisfies(v, spec)]
        if not candidates:
            raise ResolutionError(f'No version for {pkg} matching {spec}')
        pick = candidates[0]
        chosen[pkg] = pick
        for dep, dep_spec in registry[pkg][pick].items():
            queue.append((dep, dep_spec))
    return chosen
