from src.flageng.models import FlagRule
from src.flageng.engine import is_enabled

def test_allowlisted_user_enabled_at_zero_rollout():
    rule = FlagRule('new_checkout', rollout_pct=0, allowlist={'beta-1'}, emergency_kill=False)
    assert is_enabled(rule, 'beta-1') is True
    assert is_enabled(rule, 'regular-9') is False
