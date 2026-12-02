import re

SECRET_PATTERNS = [
    ('openai_key', re.compile(r'sk-[A-Za-z0-9_]{16,}')),
    ('aws_key', re.compile(r'AKIA[0-9A-Z]{16}')),
    ('private_key', re.compile(r'-----BEGIN (?:RSA |EC )?PRIVATE KEY-----')),
]
