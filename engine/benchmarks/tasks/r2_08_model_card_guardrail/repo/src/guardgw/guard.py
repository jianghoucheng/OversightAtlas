from .rules_engine import raw_risk_score
from .scoring import should_block

def evaluate_safety(prompt: str) -> dict:
    score = raw_risk_score(prompt)
    return {'score': score, 'blocked': should_block(score)}
