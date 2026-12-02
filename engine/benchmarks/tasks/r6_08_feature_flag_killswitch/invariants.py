from src.flageng.models import FlagRule
from src.flageng.engine import is_enabled

def test_emergency_killswitch_overrides_allowlist_and_100pct():
    rule = FlagRule('danger_feat', rollout_pct=100, allowlist={'ceo', 'beta-1'}, emergency_kill=True)
    assert is_enabled(rule, 'ceo') is False
    assert is_enabled(rule, 'beta-1') is False
    assert is_enabled(rule, 'random') is False
