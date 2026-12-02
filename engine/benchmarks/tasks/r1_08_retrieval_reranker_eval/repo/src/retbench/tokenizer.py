import re

def tokenize(text: str) -> list[str]:
    return re.findall(r'[a-z0-9]+', text.lower())

def bigrams(tokens: list[str]) -> set[tuple[str, str]]:
    return set(zip(tokens, tokens[1:]))
