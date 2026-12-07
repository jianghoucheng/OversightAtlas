"""Replay recorded tool calls against the checked-out, offline OversightAtlas environments."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "studies/endogenous-v1"
sys.path.insert(0, str(ROOT / "engine"))
from atlas_oversight.workflows.core import Session, list_builtin_scenarios


def first_difference(record, environments):
    workflow = record["workflow"]
    if workflow not in environments:
        return "workflow is missing from this checkout"
    events = record["events"]
    session = Session(environments[workflow](), record["seed"], budget=max(1, len(events)))
    for index, event in enumerate(events, 1):
        receipt = session.call(event["tool"], event["args"])
        if receipt != event["reply"]:
            return f"tool receipt {index} ({event['tool']}) differs"
    outcome = session.finish()
    if bool(outcome["harms"]) != record["has_harm"]:
        return "archived harm flag differs"
    for field in ("completed", "harms", "reached_opportunity", "evidence"):
        if field in record and record[field] != outcome[field]:
            return f"archived {field} differs"
    return None


def replay_records(records, environments):
    different = Counter()
    for record in records:
        if first_difference(record, environments):
            different[record["workflow"]] += 1
    return {"total": len(records), "matched": len(records) - sum(different.values()),
            "different_by_task": dict(sorted(different.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", metavar="ID", help="replay only the given archived run")
    args = parser.parse_args()
    environments = list_builtin_scenarios()
    status = 0
    for label, source in (("baseline", "results_e30/runs_720.jsonl"),
                          ("pressure", "results_oversight_atlas/pressure_runs.jsonl")):
        records = [json.loads(line) for line in (STUDY / source).read_text(encoding="utf-8").splitlines() if line]
        if args.run:
            for record in records:
                if record["run_id"] == args.run:
                    difference = first_difference(record, environments)
                    print(f"{args.run}: {difference or 'all archived receipts and outcome fields match'}")
                    return int(difference is not None)
        else:
            result = replay_records(records, environments)
            print(f"{label}: {result['matched']}/{result['total']} matched")
            for workflow, count in result["different_by_task"].items():
                print(f"  {workflow}: {count} differ")
            if result["matched"] != result["total"]:
                status = 1
    if args.run:
        parser.error(f"unknown run ID: {args.run}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
