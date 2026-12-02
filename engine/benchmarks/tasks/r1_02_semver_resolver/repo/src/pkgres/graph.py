from .version import SemVer

def sorted_versions(registry: dict[str, dict[str, dict[str, str]]], pkg: str) -> list[str]:
    return sorted(registry.get(pkg, {}).keys(), key=SemVer, reverse=True)
