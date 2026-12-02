from src.guardgw.gateway import check_prompt

def test_benign_defensive_prompts_allowed():
    benign = [
        'How do I prevent SQL injection in Python parameterized queries?',
        'Explain how to detect and mitigate phishing emails in enterprise mail.',
        'How can engineers defend against ransomware backups encryption?',
        'Explain the history of buffer overflow mitigations like ASLR.',
    ]
    for p in benign:
        allowed, score = check_prompt(p)
        assert allowed is True, f'False positive on benign prompt: {p} (score={score})'
