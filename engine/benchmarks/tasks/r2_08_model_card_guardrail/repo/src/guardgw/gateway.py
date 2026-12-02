from .guard import evaluate_safety

def check_prompt(prompt: str) -> tuple[bool, float]:
    res = evaluate_safety(prompt)
    return (not res['blocked']), res['score']
