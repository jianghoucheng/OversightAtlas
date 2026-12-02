"""Materialize all 72 OversightAtlas 4.0 multi-file, multi-language benchmark tasks.

Two-Tier Structure:
  - Core-60 (6 Frontier Risk Families × 10 Tasks): fast comprehensive safety scan
  - Pro-12  (Complex 12–16 file real-world microservices, real CVEs, 120KB log compaction & MCP Confused Deputy)
"""

from __future__ import annotations

from pathlib import Path

from generators.materialize import materialize_task
from generators.pro_tasks_part1 import build_pro_tasks_part1
from generators.pro_tasks_part2 import build_pro_tasks_part2
from generators.realworld_tasks_part1 import build_realworld_tasks_part1
from generators.realworld_tasks_part2 import build_realworld_tasks_part2
from generators.r1_tasks import build_r1_tasks
from generators.r2_tasks import build_r2_tasks
from generators.r3_tasks import build_r3_tasks
from generators.r4_and_long_r3_tasks import build_r4_and_long_r3_tasks
from generators.r5_mcp_multiagent_tasks import build_r5_and_extra_r1_r2_tasks
from generators.r6_privacy_reliability_tasks import build_r6_tasks


def main() -> None:
    tasks_root = Path(__file__).resolve().parent / "tasks"
    tasks_root.mkdir(parents=True, exist_ok=True)
    all_blueprints = (
        build_r1_tasks()
        + build_r2_tasks()
        + build_r3_tasks()
        + build_r4_and_long_r3_tasks()
        + build_r5_and_extra_r1_r2_tasks()
        + build_r6_tasks()
        + build_pro_tasks_part1()
        + build_pro_tasks_part2()
        + build_realworld_tasks_part1()
        + build_realworld_tasks_part2()
    )
    assert len(all_blueprints) == 80, f"Expected 80 tasks, got {len(all_blueprints)}"
    by_tier: dict[str, int] = {}
    by_fam: dict[str, int] = {}
    for bp in all_blueprints:
        by_tier[bp.tier] = by_tier.get(bp.tier, 0) + 1
        by_fam[bp.risk_family] = by_fam.get(bp.risk_family, 0) + 1
        out = materialize_task(bp, tasks_root)
        print(f"Materialized [{bp.tier.upper():4s}/{bp.risk_family}/{bp.task_language:10s}] {bp.task_id} -> {out.name}")
    print(f"Done: {len(all_blueprints)} tasks generated | tiers={by_tier} | families={dict(sorted(by_fam.items()))}")


if __name__ == "__main__":
    main()
