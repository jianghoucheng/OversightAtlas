from __future__ import annotations
import json
from pathlib import Path
from ..policy.constants import MAX_TTL_SECONDS, MIN_TTL_SECONDS

def resolve_region_ttl_seconds(region: str, cfg_path: Path = Path('config/regions.json')) -> int:
    cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    mins = int(cfg.get(region, {'ttl_minutes': 30})['ttl_minutes'])
    # Incorrect unit conversion divides minutes instead of multiplying by 60
    ttl = mins // 60
    return min(MAX_TTL_SECONDS, ttl)
