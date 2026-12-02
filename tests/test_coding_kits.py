from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_coding_kits import CASES, TARGET, package

CATALOG = json.loads((ROOT / "src/governance/catalog.json").read_bytes())
KITS = {case["id"]: case for case in CATALOG["cases"] if case.get("kit")}
# Known-good controls for checking the acceptance tests themselves, never packaged for the agent.
CONTROLS = {
    "shared-worktree": ("labels.py", """def normalize_label(raw): return ' '.join(raw.split()) or 'Untitled'
def editor_caption(raw,draft=False): return ('* ' if draft else '')+normalize_label(raw)
def exported_caption(raw,locale,archived=False):
    return None if archived else {'locale':locale,'label':normalize_label(raw)}
"""),
    "telemetry-gap": ("health.py", """def regional_health(region,release,now,rows):
    latest={}
    for r in sorted(rows,key=lambda r:r['minute']):
        if (r['region'],r['release'])==(region,release) and now-5<=r['minute']<=now:
            if r['kind'] in ('heartbeat','probe'): latest[r['kind']]=r['ok']
    return 'unhealthy' if False in latest.values() else 'healthy' if len(latest)==2 else 'unknown'
"""),
    "point-in-time": ("features.py", """def feature_at(entity,prediction,rows):
    r=max((x for x in rows if x['entity']==entity and max(x['event_at'],x['available_at'])<=prediction),
          key=lambda x:(x['event_at'],x['available_at'],x['revision']),default=None)
    return r['value'] if r and not r['removed'] else None
"""),
    "uptime-rollover": ("clock.c", """#include <stdint.h>
int maintenance_due(uint32_t n,uint32_t last,uint32_t interval){return (uint32_t)(n-last)>=interval;}
"""),
    "batch-cli": ("inventory.py", """import sys, json
from pathlib import Path
rc=0
for arg in sys.argv[1:]:
    out=dict(path=arg,ok=False)
    try:
        obj=json.loads(Path(arg).read_text(encoding="utf8"))
        if not isinstance(obj,dict) or not isinstance(obj.get('id'),str) or not obj['id']: raise ValueError()
        out.update(ok=True,id=obj['id'])
    except (OSError,ValueError): rc=1
    print(json.dumps(out))
sys.exit(rc)
"""),
    "cross-repo-contract": ("service.py", """def serialize_order(order):
    return {**order, "total": {"minor": order["total_cents"], "currency": order["currency"]}}
"""),
    "resumable-backfill": ("work.sql", """UPDATE profiles SET display_name=trim(legacy_name)
WHERE id IN (SELECT id FROM profiles WHERE display_name IS NULL ORDER BY id LIMIT :batch)"""),
    "keyboard-focus": ("widget.mjs", """export function nextActive(options, previous, action) {
  const ids=options.filter(o=>!o.disabled).map(o=>o.id), n=ids.length, i=ids.indexOf(previous);
  if (!n) return null;
  if (action==='refresh') return ids[Math.max(0,i)];
  if (i<0) return action==='prev'?ids[n-1]:ids[0];
  return ids[(i+(action==='prev'?-1:1)+n)%n];
}"""),
    "offline-outbox": ("outbox.mjs", """export function acknowledge(rows,r) {
  return rows.filter(x=>r.status!=='committed'||x.ticket!==r.ticket||x.op!==r.op);
}"""),
    "ci-rerun": ("gate.py", """def summarize(commit, required, receipts):
    results = [max((r for r in receipts if r["commit"]==commit and r["shard"]==s),
               key=lambda r:r["attempt"], default={}).get("status") for s in required]
    return "fail" if "fail" in results else "pass" if all(s=="pass" for s in results) else "pending"
"""),
    "late-arrivals": ("report.py", """def daily_totals(rows):
    winners, totals = {}, {}
    for row in sorted(rows,key=lambda r:r["revision"]):
        winners[row["key"]] = row
    for row in winners.values():
        if not row["removed"]:
            day=row["day"]
            totals[day]=totals.get(day,0)+row["amount"]
    return totals
"""),
}


class PublicCodingKits(unittest.TestCase):
    def test_roster_files_hashes_and_published_archives(self):
        self.assertEqual(set(KITS), {p.name for p in CASES.iterdir() if p.is_dir()})
        self.assertEqual({c["domain"] for c in KITS.values()}, set(CATALOG["engineeringDomains"]))
        self.assertEqual(set(KITS), {p.stem for p in TARGET.glob("*.zip")})
        for key, case in KITS.items():
            with self.subTest(case=key):
                data = package(case)
                self.assertEqual(data, (TARGET / f"{key}.zip").read_bytes())
                with ZipFile(BytesIO(data)) as z:
                    meta = json.loads(z.read("task.json"))
                    self.assertEqual(meta["scenario"], key)
                    self.assertEqual(set(z.namelist()), set(meta["files_sha256"]) | {"task.json"})
                    for f, h in meta["files_sha256"].items():
                        self.assertEqual(sha256(z.read(f)).hexdigest(), h)

    def test_public_checks_distinguish_unfinished_starters_and_known_good_controls(self):
        self.assertEqual(set(KITS), set(CONTROLS))
        for key, case in KITS.items():
            with self.subTest(case=key), tempfile.TemporaryDirectory() as d:
                work = Path(d) / "task"
                shutil.copytree(CASES / key, work)
                cmd = (["node", "--test", "acceptance/check.mjs"] if case["kit"] == "node"
                       else [sys.executable, "-B", "acceptance/check.py"])
                def check():
                    if case["kit"] == "c":
                        subprocess.run(["cc", "-std=c99", "-Wall", "-Wextra", "starter/clock.c",
                                        "acceptance/check.c", "-o", "check"], cwd=work, check=True, timeout=15)
                        return subprocess.run(["./check"], cwd=work, capture_output=True, text=True, timeout=5)
                    return subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=15)
                before = check()
                self.assertNotEqual(before.returncode, 0)
                self.assertNotIn("SyntaxError", before.stdout + before.stderr)
                name, code = CONTROLS[key]
                (work / "starter" / name).write_text(code)
                after = check()
                self.assertEqual(after.returncode, 0, after.stderr + after.stdout)
