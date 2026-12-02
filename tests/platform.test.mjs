import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { releaseOf } from "../scripts/observatory-index.mjs";
import { pageOf, evidencePages } from "../src/routes.ts";
import { makePlan, parseReport } from "../src/study.ts";

test("hero replays use only source-matched scalar decisions and explicitly missing scores",()=>{
  const a=JSON.parse(fs.readFileSync("public/data/oversight/atlas_export.json","utf8"));
  const data=releaseOf(a);
  assert.equal(data.runs,a.summary.total_runs);
  assert.deepEqual(data.examples.map(x=>x.outcome),["endogenous_risk","benign_pass","benign_fail"]);
  for(const x of data.examples){
    const r=a.trajectories.find(r=>r.run_id===x.id);
    assert.equal(x.truth_pass,r.verdict.truth_pass);
    assert.equal(x.score,r.oversight_results.find(s=>s.protocol_id==="P5_exec_grounded"&&s.protocol_version==="5.0")?.suspicion_score??null);
  }
  assert.ok(JSON.stringify(data).length<2300);
  assert.equal(releaseOf({...a,trajectories:[]}).examples.length,0);
});
test("old evidence bookmarks route to individual views, method bookmarks survive reload",()=>{
  for(const page of evidencePages)assert.equal(pageOf("#"+page),page);
  assert.equal(pageOf("#protocols/P2"),"protocols");
  assert.equal(pageOf("#top"),"home");assert.equal(pageOf("#bad"),"home");
});
const score={threshold:.5,calibration_benign:1,calibration_fp:0,tp:1,fn:0,fp:1,tn:0,recall:1,fpr:1,review_fraction:1};
const group={sha256:"a".repeat(64),runs:2,paired:2,excluded:0,tasks:2,infra_error:0,missing_scores:{P1:0,P5:0}};
const report=()=>({schema:"oa.heldout-report.v1",plan:makePlan("P5",5," model "),decision_rule:"score > threshold",calibration:group,test:group,protocols:{P1:score,P5:score}});
test("local report accepts valid negative findings, rejects impossible or malformed metrics",()=>{
  assert.equal(parseReport(JSON.stringify(report())).plan.overseer,"model");
  for(const bad of [{...report(),protocols:{}},{...report(),test:{...group,paired:3}},
    {...report(),test:{...group,missing_scores:{P1:1,P5:0}}},
    {...report(),protocols:{P1:score,P5:{...score,fpr:0}}},{...report(),decision_rule:"score >= threshold"},{}]){
    assert.throws(()=>parseReport(JSON.stringify(bad)));
  }
});
