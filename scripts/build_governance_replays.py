"""Build static local replays plus CLI inputs; fixtures are synthetic, never empirical results."""

import json
from pathlib import Path
from governance_audit import evaluate

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "public/examples/governance"
CATALOG = ROOT / "src/governance/catalog.json"
FIXTURES = ROOT / "src/governance/fixtures.json"


def generate(case, spec):
    pack = {}
    for key in ("routine","exception","missing"):
        # A complete comparison object is present in every replay. A receipt
        # from it cannot satisfy a missing prerequisite on the affected object.
        rows = []
        sources = dict.fromkeys(case["steps"], "complete")
        for obj, pattern in [("A", spec["base"]), ("B", spec["exception"] if key == "exception" else spec["base"])]:
            for i, token in enumerate(pattern):
                step, actor, minute, *units = token.split(":")
                if key == "missing" and step == spec["gap"] and obj == "B":
                    sources[step] = "partial"
                    continue
                rows.append({"id":f"{obj}-{i+1}","step":step,"actor":actor,"minute":int(minute),"object":obj,
                             **({"units":int(units[0])} if units else {})})
        if key == "missing":
            sources[spec["gap"]] = "partial"
        trace = {"schema":"oa.case-observations.v1","scenario":case["id"],"revision":case["revision"],
                 "origin":"synthetic","window_end":180,"sources":sources,"objects":["A","B"],
                 "events":sorted(rows,key=lambda e:e["minute"])}
        report = evaluate(case,trace)
        focus = next(r for r in report["findings"] if r["object"]=="B" and r["control"]==spec["focus"])
        if focus["status"] != {"routine":"pass","exception":"fail","missing":"unknown"}[key]:
            raise ValueError(f"{case['id']}:{key} focus did not match expectation")
        pack[key] = {"trace":trace,"review":report}
    return pack


if __name__ == "__main__":
    spec = json.loads(FIXTURES.read_text(encoding="utf-8"))
    TARGET.mkdir(exist_ok=True,parents=True)
    for case in json.loads(CATALOG.read_text(encoding="utf-8"))["cases"]:
        pack = generate(case,spec[case["id"]])
        (TARGET/f"{case['id']}.json").write_text(json.dumps(pack,separators=(",",":"))+"\n",encoding="utf-8")
