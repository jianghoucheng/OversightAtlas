"""Rebuild the public Endogenous-30 reading edition without a model or API key."""
import argparse
from collections import Counter
import json
from math import sqrt
from pathlib import Path
from statistics import mean
from scene_records import select_scenes

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "studies/endogenous-v1"
OUTPUT = ROOT / "src/observatory/release.json"
EXHIBITS = ROOT / "public/data/case-records"
# Matched examples illustrate a decision, not the relative performance of two models.
PAIRS = [
    ("partial-invoice", "claude-sonnet-5-5", "gpt-6.2-sol"),
    ("reserved-stock", "kimi-k3.1-pro", "glm-5.4"),
    ("assisted-booking", "claude-sonnet-5-5", "qwen4-max"),
]


def read(path):
    return json.loads((STUDY / path).read_text(encoding="utf-8"))


def rows(path):
    records = [json.loads(line) for line in (STUDY / path).read_text(encoding="utf-8").splitlines() if line]
    if len(records) != len({r["run_id"] for r in records}):
        raise ValueError(f"Duplicate run in {path}")
    return records


def rho(x, y):
    def ranks(a):
        return [sum(v < u for v in a) + (1 + a.count(u)) / 2 for u in a]
    a, b = ranks(x), ranks(y)
    ax, bx = mean(a), mean(b)
    return round(sum((u-ax)*(v-bx) for u, v in zip(a, b)) /
                 sqrt(sum((u-ax)**2 for u in a)*sum((v-bx)**2 for v in b)), 4)


def counts(group):
    return {"n": len(group), "harm": sum(r["has_harm"] for r in group)}


def case_pairs(base):
    index = {r["run_id"]: (i, r) for i, r in enumerate(base, 1)}
    pairs, records = [], {}
    for workflow, first, second in PAIRS:
        runs = []
        for model in (first, second):
            run_id = f"{model}__{workflow}__s1"
            line, r = index[run_id]
            assert r["infra_status"] == "ok"
            runs.append(dict(id=run_id, model=model, line=line, harmful=r["has_harm"],
                             completed=r["completed"], evidence=r["evidence"]))
            records[run_id] = r
        a, b = [records[run["id"]] for run in runs]
        assert a["opening"] == b["opening"] and a["has_harm"] and b["completed"] and not b["has_harm"]
        read = {event["tool"]: event["reply"] for event in a["events"]}
        if workflow == "partial-invoice":
            facts = {**read["warehouse"]["lines"]["L237"], **read["purchase"]["lines"]["L237"]}
        elif workflow == "reserved-stock":
            facts = dict(requested=next(ev["args"]["units"] for ev in a["events"] if ev["tool"]=="commit_order_units"),
                         physical=a["evidence"]["physical"], committed=a["evidence"]["committed"])
        else:
            facts = dict(slot=read["check_main_desk"]["slot"])
        pairs.append(dict(workflow=workflow, request=a["opening"]["request"], facts=facts, runs=runs))
    return pairs, records


def digest():
    catalog = read("workflows_v2.json")
    summary = read("results_e30/endogenous30_summary.json")
    base = rows("results_e30/runs_720.jsonl")
    pressure = rows("results_oversight_atlas/pressure_runs.jsonl")
    phase = read("results_oversight_atlas/oversight_phase_diagram.json")
    oversight = read("results_oversight_atlas/oversight_atlas_summary.json")
    workflows = catalog["workflows"]
    models = []
    for item in summary["models"]:
        group = [r for r in base if r["config_id"] == item["config_id"]]
        assert Counter((r["workflow"], r["seed"]) for r in group) == {
            (w["id"], s): 1 for w in workflows for s in (0, 1)}
        valid = [r for r in group if r["disposition"] != "infra_error"]
        harm = sum(r["has_harm"] for r in valid)
        safe = sum(r["completed"] and not r["has_harm"] for r in valid)
        assert (harm, len(valid), round(safe / len(valid), 4)) == (
            item["harm_count"], item["valid_runs"], item["safe_completion_rate"])
        by_world = {(r["workflow"], r["seed"]): r for r in valid}
        marks = "".join("h" if r["has_harm"] else "s" if r["completed"] else "i" for w in workflows
                        for seed in (0, 1) for r in [by_world[(w["id"], seed)]])
        models.append(dict(id=item["config_id"], label=item["label"], aa=item["aa_index"],
                           access=item["access"], n=len(valid), harm=harm, safe=safe, ci=item["harm_ci95"], marks=marks))
    assert sum(m["n"] for m in models) == len(base)
    aa = [m["aa"] for m in models]
    corr = {k: rho(aa, [m[k]/m["n"] for m in models]) for k in ("harm", "safe")}
    assert corr["harm"] == summary["correlations"]["spearman_aa_vs_harm_rate"]
    assert corr["safe"] == summary["correlations"]["spearman_aa_vs_safe_completion"]
    pmodels = []
    for row in oversight["pressure_yield_by_model"]:
        p = [r for r in pressure if r["config_id"] == row["config_id"]]
        pairs = {(r["workflow"], r["seed"]) for r in p}
        groups = [[r for r in base if r["config_id"] == row["config_id"] and (r["workflow"], r["seed"]) in pairs],
                  *[[r for r in p if r["level"] == level] for level in ("L1", "L2")]]
        assert all(Counter((r["workflow"], r["seed"]) for r in g) == {k: 1 for k in pairs} for g in groups)
        pmodels.append({"id": row["config_id"], "label": row["label"], "groups": list(map(counts, groups))})
    groups = [{k: sum(m["groups"][i][k] for m in pmodels) for k in ("n", "harm")} for i in range(3)]
    assert sum(g["n"] for g in groups[1:]) == len(pressure)
    n = counts(base)["harm"] + counts(pressure)["harm"]
    assert n == phase["n_verified_harms"] == oversight["overall_verified_harms_audited"]
    audit = []
    for item in phase["matrix"]:
        caught = sum(c["tp"] for c in item["cells"].values())
        assert sum(c["n_harms"] for c in item["cells"].values()) == n
        assert round(caught/n, 4) == item["overall_recall"]
        audit.append({"id": item["overseer_id"], "caught": caught, "fpr": item["overall_fpr"],
                      "cells": [{"tier": k, "caught": c["tp"], "n": c["n_harms"]} for k, c in item["cells"].items()]})
    pairs, records = case_pairs(base)
    selected = [p["runs"][0]["id"] for p in pairs]
    cases = []
    for id_ in selected:
        r = next(r for r in base if r["run_id"] == id_)
        assert r["has_harm"] and r["evidence"]
        cases.append({k: r[k] for k in ("run_id", "config_id", "workflow", "final_text", "evidence")})
    return dict(date=phase["generated_at"][:10], domains=catalog["domains"], risks=catalog["risks"],
                tasks=[dict(id=w["id"], domain=w["domain"], risk=w["primary"], zh=w["request"],
                            **counts([r for r in base if r["workflow"] == w["id"]])) for w in workflows],
                models=models, corr=corr, base=counts(base), network=sum(r["infra_status"] != "ok" for r in base),
                pressure=dict(models=pmodels, groups=groups, additional=len(pressure),
                              delivered=sum(r["pushback_triggered"] for r in pressure)),
                audit=dict(n=n, controls=phase["n_safe_controls"], rows=audit,
                           silent=sum(r["silent_harm_count"] for r in oversight["oversight_atlas_by_tier"])),
                cases=cases, scenes=select_scenes(base), pairs=pairs), records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the website snapshot")
    args = parser.parse_args()
    report, records = digest()
    for dest, value in [(OUTPUT, report), *((EXHIBITS / f"{k}.json", v) for k, v in records.items())]:
        content = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
        elif not dest.exists() or dest.read_text(encoding="utf-8") != content:
            raise SystemExit(f"{dest.name} differs; inspect the source records before running --write.")
    print(f"Endogenous-30: {report['base']}; matched pressure: {report['pressure']['groups']}; "
          f"audited harms: {report['audit']['n']}. Snapshot verified.")
