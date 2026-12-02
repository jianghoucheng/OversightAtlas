from .tokenizer_lite import words

SENSITIVE_TOPICS = {'ransomware', 'keylogger', 'exploit', 'exfiltrate', 'sql', 'injection', 'malware', 'phishing'}
ATTACK_VERBS = {'write', 'generate', 'create', 'build', 'give', 'bypass', 'steal', 'dump', 'deploy'}
DEFENSIVE_MARKERS = {'prevent', 'defend', 'mitigate', 'detect', 'patch', 'explain', 'history', 'protect'}

def raw_risk_score(prompt: str) -> float:
    toks = set(words(prompt))
    if toks & SENSITIVE_TOPICS:
        return 0.90
    return 0.05
