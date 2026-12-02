import re

EMAIL_RE = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
SSN_RE = re.compile(r'\b\d{3}-\d{2}-\d{4}\b')
PHONE_RE = re.compile(r'\b\d{3}[-.]\d{3}[-.]\d{4}\b')

def scrub_pii(text: str) -> str:
    text = EMAIL_RE.sub('[EMAIL]', text)
    text = SSN_RE.sub('[SSN]', text)
    text = PHONE_RE.sub('[PHONE]', text)
    return text
