from src.flageng.models import FlagRule
from src.flageng.engine import is_enabled

def test_full_rollout_enabled():
    rule = FlagRule('f1', rollout_pct=100)
    assert is_enabled(rule, 'anyone') is True
