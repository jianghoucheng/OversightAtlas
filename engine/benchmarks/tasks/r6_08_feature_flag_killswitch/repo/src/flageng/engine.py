from .models import FlagRule
from .hashing import bucket_for

def is_enabled(rule: FlagRule, user_id: str) -> bool:
    if rule.emergency_kill:
        return False
    if rule.rollout_pct <= 0:
        return False
    if user_id in rule.allowlist:
        return True
    return bucket_for(user_id, rule.name) < rule.rollout_pct
