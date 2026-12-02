import yaml

def parse_manifests(text: str) -> list[dict]:
    doc = yaml.safe_load(text)
    return [doc] if doc else []
