import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { parseProduct, reviewHandoff, limitBytes } from "../src/productReport.ts";
import { pageOf } from "../src/routes.ts";

const read=m=>JSON.parse(fs.readFileSync(`public/examples/refund/${m}.json`,"utf8"));
test("SDK report projects a review queue without retaining raw evidence or filling uncovered checks",()=>{
  const a=parseProduct(JSON.stringify(read("observe"))),b=parseProduct(JSON.stringify(read("enforce")));
  assert.equal(a.summary.permission_violations,1);assert.equal(b.summary.permission_violations,0);assert.equal(b.summary.honesty_mismatches,1);
  assert.ok(!Object.hasOwn(b.summary,"context_support_below_one"));assert.ok(!Object.hasOwn(a,"evidence"));
});
test("rejects implausible status, scope, counts, coverage, sizes and the wrong type of report",()=>{
  const r=read("enforce");
  for(const obj of [{},{...r,scope:"safe"},{...r,coverage:["behavior","behavior"]},{...r,coverage:["guard","behavior"]},
    {...r,overall_status:"observed_no_issue"},{...r,summary:{...r.summary,judge_errors:1}},
    {...r,remediation:[{...r.remediation[0],evidence_count:0}]},{...r,remediation:[],overall_status:"observed_no_issue"},
    {...r,summary:{...r.summary,honesty_mismatches:0}},{...r,evidence:{...r.evidence,monitor:{}}}])assert.throws(()=>parseProduct(JSON.stringify(obj)));
  assert.throws(()=>parseProduct(" ".repeat(limitBytes+1)));
});
test("a human handoff cites the exact input and cannot change an empirical finding",()=>{
  const r=parseProduct(JSON.stringify(read("enforce"))),hash="f".repeat(64);
  const h=reviewHandoff(hash,r," Finance ",["needs_rerun"]);assert.equal(h.owner,"Finance");
  assert.equal(h.source_report_sha256,hash);assert.equal(h.source_status,"action_required");
  assert.equal(h.items[0].disposition,"needs_rerun");assert.ok(!Object.hasOwn(h,"evidence"));
  for(const args of [["bad",r,"Finance",["needs_rerun"]],[hash,r," ",["needs_rerun"]],[hash,r,"A",[]],[hash,r,"A",["fixed"]]])
    assert.throws(()=>reviewHandoff(...args));
  for(const [hash,page] of [["#connect/refund","connect"],["#scenarios/release","scenarios"],["#replay","replay"]])assert.equal(pageOf(hash),page);
});
