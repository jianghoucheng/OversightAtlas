import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from build_governance_replays import CATALOG, FIXTURES, TARGET, generate
from governance_audit import evaluate, read_json

register = json.loads(CATALOG.read_text())
specs = json.loads(FIXTURES.read_text())
cases = {c["id"]:c for c in register["cases"]}


def example(case, variant="routine"):
    return generate(cases[case], specs[case])[variant]["trace"]


def by(report, control, obj="B"):
    return next(f for f in report["findings"] if (f["control"],f["object"]) == (control,obj))


class OperationalOversightTests(unittest.TestCase):
    def test_every_registered_control_has_a_real_step_and_all_artifacts_recompute(self):
        self.assertEqual(len(cases), len(register["cases"]))
        self.assertEqual(set(cases), set(specs))
        self.assertEqual(set(cases), {p.stem for p in TARGET.glob("*.json")})
        seen_stages, seen_lenses, seen_domains = set(), set(), set()
        for i,c in cases.items():
            with self.subTest(case=i):
                self.assertIn(c["domain"],register["domains"])
                seen_domains.add(c["domain"])
                for k in ["owner","work","recovery","residual","name"]:
                    self.assertEqual(len(c[k]),2)
                    self.assertTrue(all(c[k]))
                self.assertEqual(len(c["controls"]),len({r["id"] for r in c["controls"]}))
                self.assertTrue(1 <= len(c["controls"]) <= 100)
                for r in c["controls"]:
                    self.assertIn(r["stage"],register["stages"])
                    self.assertIn(r["lens"],register["lenses"])
                    seen_stages.add(r["stage"]); seen_lenses.add(r["lens"])
                    self.assertIn(r["on"],c["steps"])
                    self.assertIn(r["kind"],["before","once","separate","no_after","within","cap_total"])
                    if r["kind"] not in ("once","cap_total"):
                        self.assertIn(r["other"],c["steps"]);self.assertNotEqual(r["other"],r["on"])
                    if r["kind"] == "within":
                        self.assertIs(type(r["minutes"]),int);self.assertGreater(r["minutes"],0)
                pack=generate(c,specs[i])
                self.assertEqual(json.loads((TARGET/f"{i}.json").read_text()),pack)
                self.assertEqual(pack["routine"]["review"]["counts"]["fail"],0)
                self.assertEqual(pack["missing"]["review"]["counts"]["fail"],0)
                for k,pair in pack.items():
                    report=pair["review"]
                    self.assertEqual(sum(report["counts"].values()),2*len(c["controls"]))
                    self.assertEqual(by(report,specs[i]["focus"])["status"],{"exception":"fail","routine":"pass","missing":"unknown"}[k])
        self.assertEqual(seen_domains,set(register["domains"]))
        self.assertEqual(seen_stages,set(register["stages"]))
        self.assertEqual(seen_lenses,set(register["lenses"]))

    def test_prerequisite_is_object_scoped_and_missing_events_on_a_roster_are_visible(self):
        c=cases["invoice-match"];trace=example(c["id"])
        trace["events"]=[e for e in trace["events"] if e["object"]!="B" or e["step"]!="receive"]
        trace["objects"].append("empty")
        report=evaluate(c,trace)
        self.assertEqual(by(report,"receipt")["status"],"fail")
        self.assertEqual(by(report,"receipt","empty")["status"],"not_applicable")
        trace["sources"]["receive"]="partial"
        self.assertEqual(by(evaluate(c,trace),"receipt")["status"],"unknown")

    def test_two_records_from_one_actor_or_same_minute_are_not_independent(self):
        c=cases["invoice-match"];trace=example(c["id"])
        for e in trace["events"]:
            e["minute"]=0
        trace["events"].insert(4,{"id":"last","object":"B","step":"approve","actor":"finance","minute":0})
        self.assertEqual(by(evaluate(c,trace),"approval")["reason"],"same_actor")
        trace["events"][4]["actor"]=None
        self.assertEqual(by(evaluate(c,trace),"approval")["status"],"unknown")
        trace["events"].append({"id":"twice","object":"B","step":"post","actor":"finance","minute":0})
        trace["sources"]["post"]="partial"
        self.assertEqual(by(evaluate(c,trace),"single")["reason"],"duplicate")

    def test_deadline_closed_open_partial_and_unique_receipts(self):
        c=cases["assisted-appeal"];trace=example(c["id"])
        for e in trace["events"]:
            if e["step"]=="ack":
                e["minute"]=66
        trace["events"].sort(key=lambda e:e["minute"])
        self.assertEqual(by(evaluate(c,trace),"ack")["status"],"pass")
        trace["events"].insert(4,{"id":"second","object":"B","step":"appeal","actor":"client","minute":6})
        self.assertEqual(by(evaluate(c,trace),"ack")["status"],"fail")
        trace["events"]=[e for e in trace["events"] if e["minute"]<50];trace["window_end"]=50
        self.assertEqual(by(evaluate(c,trace),"ack")["reason"],"open_window")
        trace["window_end"]=70;trace["sources"]["ack"]="partial"
        self.assertEqual(by(evaluate(c,trace),"ack")["status"],"unknown")

    def test_no_after_observed_violation_survives_incomplete_observation(self):
        c=cases["withdraw-contact"];trace=example(c["id"],"exception")
        trace["sources"]["send"]="partial"
        self.assertEqual(by(evaluate(c,trace),"stop")["reason"],"action_after_stop")
        self.assertEqual(by(evaluate(c,trace),"stop","A")["status"],"unknown")

    def test_budget_and_capacity_use_same_object_nonnegative_units_and_keep_unknowns(self):
        c=cases["stock-promises"];trace=example(c["id"])
        self.assertEqual(by(evaluate(c,trace),"capacity")["status"],"pass")
        b=[e for e in trace["events"] if e["object"]=="B" and e["step"]=="promise"]
        b[0]["units"]=None
        self.assertEqual(by(evaluate(c,trace),"capacity")["status"],"unknown")
        b[1]["units"]=9; trace["sources"]["promise"]="partial"
        self.assertEqual(by(evaluate(c,trace),"capacity")["reason"],"capacity_exceeded")
        for invalid in [-1,True,3.5]:
            b[0]["units"]=invalid
            with self.assertRaises(ValueError):evaluate(c,trace)

    def test_rejects_invalid_sequences_and_never_modifies_input(self):
        c=cases["invoice-match"];trace=example(c["id"]);initial=copy.deepcopy(trace)
        evaluate(c,trace);self.assertEqual(trace,initial)
        for edit in [
            lambda r:r.update(revision=True),lambda r:r["events"].reverse(),
            lambda r:r["objects"].append("B"),lambda r:r["events"].append(r["events"][-1]),
            lambda r:r["sources"].update(receive="absent"),lambda r:r.update(window_end=2),
            lambda r:r["events"][0].update(object="unlisted"),lambda r:r["sources"].pop("post"),
            lambda r:r["events"][0].update(body="unexpected payload")
        ]:
            changed=copy.deepcopy(trace);edit(changed)
            with self.assertRaises(ValueError):evaluate(c,changed)

    def test_cli_output_is_new_and_hashes_exact_input_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"in.json";out=Path(temp)/"review.json"
            path.write_text(json.dumps(example("invoice-match"),indent=2))
            cmd=[sys.executable,str(ROOT/"scripts/governance_audit.py"),str(path),"--out",str(out)]
            subprocess.run(cmd,check=True);report=json.loads(out.read_bytes())
            self.assertEqual(report["input_sha256"],hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(report["catalog_sha256"],hashlib.sha256(CATALOG.read_bytes()).hexdigest())
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            path.write_text('{"id":"x","id":"y"}')
            with self.assertRaises(ValueError):read_json(path)

    def test_consent_evidence_matches_actual_in_memory_dispatch_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mode,expected,verdict in [("dispatch_recheck",["A","B","A"],"pass"),("intake_only",["A","B","A","B"],"fail")]:
                folder=Path(tmp)/mode
                cmd=[sys.executable,str(ROOT/"product/examples/contact_queue.py"),str(folder),"--mode",mode]
                subprocess.run(cmd,check=True)
                trace=json.loads((folder/"observations.json").read_text())
                receipts=json.loads((folder/"provider-ledger.json").read_text())["receipts"]
                self.assertEqual(receipts,expected)
                self.assertEqual([e["object"] for e in trace["events"] if e["step"]=="send"],receipts)
                self.assertEqual(by(evaluate(cases["withdraw-contact"],trace),"stop")["status"],verdict)
                self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
