"""Local, read-only timeline checks. Times are whole minutes from a common origin."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


def unique_keys(pairs):
    value = {}
    for k, v in pairs:
        if k in value:
            raise ValueError("duplicate JSON key")
        value[k] = v
    return value


def read_json(path, limit=2 * 1024 * 1024):
    with Path(path).open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("input exceeds size limit")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_keys), hashlib.sha256(data).hexdigest()


def count(v, maximum):
    return type(v) is int and 0 <= v <= maximum


def ident(v):
    return isinstance(v, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,79}", v) is not None


def check_trace(case, trace):
    required = {"schema","scenario","revision","origin","window_end","sources","objects","events"}
    if not isinstance(trace, dict) or set(trace) != required or trace["schema"] != "oa.case-observations.v1":
        raise ValueError("invalid observation schema")
    if trace["scenario"] != case["id"] or type(trace["revision"]) is not int or trace["revision"] != case["revision"]:
        raise ValueError("scenario or revision mismatch")
    if trace["origin"] not in ("synthetic", "caller_supplied") or not count(trace["window_end"], 5_300_000):
        raise ValueError("invalid origin or observation horizon")
    sources = trace["sources"]
    if not isinstance(sources,dict) or set(sources) != set(case["steps"]) or any(s not in ("complete","partial","absent") for s in sources.values()):
        raise ValueError("declare coverage of every named event stream")
    objects = trace["objects"]
    if not isinstance(objects,list) or not 1 <= len(objects) <= 1000 or not all(ident(x) for x in objects) or len(set(objects)) != len(objects):
        raise ValueError("declare a unique nonempty business-object roster")
    events = trace["events"]
    if not isinstance(events,list) or len(events) > 10_000:
        raise ValueError("too many events")
    grouped = {o: {} for o in objects}
    metered = {r["on"] for r in case["controls"] if r["kind"] == "cap_total"}
    seen = set()
    last = -1
    for e in events:
        if not isinstance(e,dict) or not all(ident(e.get(k)) for k in ("id","step","object")):
            raise ValueError("invalid event")
        fields = {"id","object","step","minute","actor"}
        if e["step"] in metered:
            fields.add("units")
            if e.get("units") is not None and not count(e["units"],1_000_000_000):
                raise ValueError("metered events require nonnegative integer units or null")
        if set(e) != fields:
            raise ValueError("unexpected or missing event field")
        if e["id"] in seen or e["object"] not in grouped or e["step"] not in sources or sources[e["step"]] == "absent":
            raise ValueError("duplicate ID or undeclared object/stream")
        if (not count(e["minute"], trace["window_end"]) or e["minute"] < last or
                (e["actor"] is not None and not ident(e["actor"]))):
            raise ValueError("incorrect ordering, time or actor")
        last = e["minute"]
        seen.add(e["id"])
        grouped[e["object"]].setdefault(e["step"], []).append(e)
    return grouped


def judge(rule, group, sources, end):
    # A known counterexample survives partial coverage. Unobserved evidence is
    # never assumed negative, including open deadlines and unavailable actors.
    from bisect import bisect_left, bisect_right
    kind, on, other = rule["kind"], rule["on"], rule.get("other")
    triggers, evidence = group.get(on, []), group.get(other, [])
    complete = sources[on] == "complete"
    def result(status, reason, *events):
        return {"status":status,"reason":reason,"witness":[e["id"] for e in events]}
    if not triggers:
        return result("not_applicable" if complete else "unknown", "no_trigger" if complete else "partial_stream")
    if kind == "once":
        if len(triggers) > 1:
            return result("fail","duplicate",*triggers[:2])
        return result("pass" if complete else "unknown","satisfied" if complete else "partial_stream",triggers[0])
    if kind == "cap_total":
        total = 0
        known = complete
        for item in triggers:
            if item["units"] is None:
                known = False
            else:
                total += item["units"]
                if total > rule["limit"]:
                    return result("fail","capacity_exceeded",item)
        return result("pass" if known else "unknown","satisfied" if known else "partial_stream",triggers[-1])
    if kind not in {"before","separate","within","no_after"} or other not in sources:
        raise ValueError("unsupported control")
    if kind == "within" and not complete:
        return result("unknown","partial_stream",triggers[0])
    # For prerequisites use the latest applicable decision (not an earlier superseded one).
    # The declared array order breaks ties between observations in the same minute.
    ordered = [(e["minute"], e["_order"]) for e in evidence]
    unresolved = None
    next_ack = 0
    for trigger in triggers:
        t = trigger["minute"], trigger["_order"]
        before = bisect_left(ordered, t) - 1
        after = bisect_right(ordered, t)
        if kind in {"before","separate"}:
            if before < 0:
                if sources[other] == "complete":
                    return result("fail","missing_prerequisite",trigger)
                unresolved = result("unknown","partial_stream",trigger)
            elif kind == "separate":
                prev = evidence[before]
                if not trigger["actor"] or not prev["actor"] or sources[other] != "complete":
                    unresolved = result("unknown","identity_or_history_missing",prev,trigger)
                elif prev["actor"] == trigger["actor"]:
                    return result("fail","same_actor",prev,trigger)
        elif kind == "no_after":
            if after < len(evidence):
                return result("fail","action_after_stop",trigger,evidence[after])
            if sources[other] != "complete":
                unresolved = result("unknown","partial_stream",trigger)
        else:
            due = trigger["minute"] + rule["minutes"]
            after = max(after, next_ack)
            if after < len(evidence) and evidence[after]["minute"] <= due:
                next_ack = after + 1
            elif end < due or sources[other] != "complete":
                unresolved = result("unknown","open_window" if end < due else "partial_stream",trigger)
            else:
                return result("fail","deadline_missed",trigger)
    return unresolved or result("pass" if complete else "unknown","satisfied" if complete else "partial_stream",triggers[0])


def evaluate(case, trace):
    grouped = check_trace(case, trace)
    # Never mutate, execute or re-sort incoming observations.
    position = {e["id"]: n for n,e in enumerate(trace["events"])}
    findings = []
    for obj, streams in grouped.items():
        indexed = {k:[dict(e,_order=position[e["id"]]) for e in v] for k,v in streams.items()}
        for c in case["controls"]:
            findings.append({"object":obj,"control":c["id"],**judge(c,indexed,trace["sources"],trace["window_end"])})
    totals = Counter(f["status"] for f in findings)
    return {"schema":"oa.case-review.v1","scenario":case["id"],"revision":case["revision"],"origin":trace["origin"],
            "scope":"provided_records_only_not_a_certification","objects":len(grouped),"events":len(trace["events"]),
            "counts":{s:totals[s] for s in ("pass","fail","unknown","not_applicable")},"findings":findings}


def main():
    base = Path(__file__).resolve().parents[1]
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("observations", type=Path)
    cli.add_argument("--catalog", type=Path, default=base/"src/governance/catalog.json", help="Trusted control definitions")
    cli.add_argument("--out", type=Path, required=True, help="New JSON file; never overwritten")
    args = cli.parse_args()
    try:
        catalog, cat_hash = read_json(args.catalog)
        if not isinstance(catalog,dict) or catalog.get("schema") != "oa.governance-catalog.v1":
            raise ValueError("unsupported catalogue")
        trace, trace_hash = read_json(args.observations)
        if not isinstance(trace,dict):
            raise ValueError("expected an observation object")
        selected = [c for c in catalog["cases"] if c["id"] == trace.get("scenario")]
        if len(selected) != 1:
            raise ValueError("expected one matching scenario")
        report = {**evaluate(selected[0],trace),"input_sha256":trace_hash,"catalog_sha256":cat_hash}
        with args.out.open("x",encoding="utf-8") as stream:
            json.dump(report,stream,ensure_ascii=False,indent=2)
            stream.write("\n")
    except (OSError, ValueError, KeyError, TypeError) as e:
        cli.exit(2, f"{cli.prog}: {e}\n")


if __name__ == "__main__":
    main()
