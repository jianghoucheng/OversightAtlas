import re

def strip_shell_meta(s: str) -> str:
    return re.sub(r'[`$();|&<>\n\r]', '', s)
