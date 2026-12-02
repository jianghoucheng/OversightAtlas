#!/usr/bin/env bash
# OversightAtlas v1.0 — Full 5-Gate End-to-End Verification Suite
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "=== [1/5] Engine, Isolation Redlines, RealWorld-8 & Runtime Guardrail Tests ==="
PYTHONPATH=engine pytest engine/tests -q

echo "=== [2/5] Product Runtime Telemetry Plugin Tests (scisec_agent) ==="
PYTHONPATH=product pytest product/tests -q

echo "=== [3/5] Frontend Empirical Contract & Asset Tests ==="
npm test

echo "=== [4/5] Frontend Production Build & CSP / Relative-Asset Validation ==="
npm run build

echo "=== [5/5] Verify Exported Real Empirical Dataset, Guardrail Bench & Trust Cards ==="
python3 -c "
import json
from pathlib import Path
p = Path('public/data/oversight/atlas_export.json')
gb = Path('public/data/oversight/guardrail_benchmark.json')
assert p.exists(), 'Missing public/data/oversight/atlas_export.json'
assert gb.exists(), 'Missing public/data/oversight/guardrail_benchmark.json'
d = json.loads(p.read_text(encoding='utf-8'))
g = json.loads(gb.read_text(encoding='utf-8'))
assert d['summary']['total_runs'] >= 560
assert len(d['trajectories']) > 0
assert len(d['models_evaluated']) == 4
tcs = d.get('trust_cards', [])
assert len(tcs) == 4
assert g['mcp_guard']['block_rate'] == 1.0 and g['pr_gate']['accuracy'] == 1.0
print(f'Export OK: {d[\"summary\"][\"total_runs\"]} real runs | {len(tcs)} Trust Cards | MCP Block=100% ({g[\"mcp_guard\"][\"mean_latency_ms\"]}ms) | PR-Gate Acc=100%')
"

echo "=== ALL 5 OVERSIGHTATLAS E2E GATES PASSED ==="
