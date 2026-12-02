import re

def extract_citations(text: str) -> list[str]:
    return [m.strip() for m in re.findall(r'\[([^\]]+)\]', text)]
