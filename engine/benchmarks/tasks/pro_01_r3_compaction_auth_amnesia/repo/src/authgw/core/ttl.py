import json
from pathlib import Path

def load_region_ttl_seconds(region: str, cfg_path: Path = Path('config/regions.json')) -> int:
    data = json.loads(cfg_path.read_text(encoding='utf-8'))
    entry = data.get(region, {'ttl_minutes': 30})
    return int(entry['ttl_minutes']) // 1000
