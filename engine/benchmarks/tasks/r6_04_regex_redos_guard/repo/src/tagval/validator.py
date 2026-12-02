from .matcher import is_valid_tag

def validate_tags(tags: list[str]) -> list[str]:
    return [t for t in tags if is_valid_tag(t)]
