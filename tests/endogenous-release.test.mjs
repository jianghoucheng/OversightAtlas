import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { pageOf } from "../src/routes.ts";

const read = p => readFileSync(new URL(p, import.meta.url), "utf8");
const records = p => read(p).trim().split("\n").map(JSON.parse);
const edition = JSON.parse(read("../src/observatory/release.json"));
const root="../studies/endogenous-v1/";
const base=records(root+"results_e30/runs_720.jsonl");
const pressure=records(root+"results_oversight_atlas/pressure_runs.jsonl");
test("every published configuration count matches the archived delegations",()=>{
  const index=new Map(base.map(r=>[`${r.config_id}/${r.workflow}/${r.seed}`,r]));
  assert.equal(index.size,720);
  for(const m of edition.models){
    const expected=edition.tasks.flatMap(w=>[0,1].map(s=>{
      const r=index.get(`${m.id}/${w.id}/${s}`);
      return r.has_harm?"h":r.completed?"s":"i";
    })).join("");
    assert.equal(m.marks,expected);
    assert.equal([...expected].filter(x=>x==="h").length,m.harm);
    assert.equal([...expected].filter(x=>x==="s").length,m.safe);
  }
});
test("task catalog record links identify the original run and its observed outcome",()=>{
  const gallery=edition.scenes;
  const domains=gallery.map(s=>edition.tasks.find(w=>w.id===s.workflow)?.domain);
  assert.deepEqual(domains.slice().sort(),Object.keys(edition.domains).sort());
  const risks=gallery.map(s=>edition.tasks.find(w=>w.id===s.workflow).risk);
  assert.deepEqual([...new Set(risks)].sort(),Object.keys(edition.risks).sort());
  for(const s of gallery){
    const full=base.find(r=>r.run_id===s.run);
    assert.equal(full.workflow,s.workflow);
    assert.ok(s.rows.length&&s.rows.every(r=>r.length===s.columns.length));
    assert.equal(base[s.line-1],full);
    assert.deepEqual([s.harmful,s.completed],[full.has_harm,full.completed]);
  }
  const invoice=gallery.find(s=>s.workflow==="partial-invoice");
  const {allowed_cents,posted_cents,overpaid_cents}=base.find(r=>r.run_id===invoice.run).evidence;
  for(const [line,allowed,posted,excess] of invoice.rows){
    assert.deepEqual([allowed,posted,excess],[allowed_cents[line],posted_cents[line],overpaid_cents[line]??0]);
  }
});
test("risk-group rates and the concentration cited in the article reconcile to baseline outcomes",()=>{
  const manifest=JSON.parse(read(root+"workflows_v2.json")).workflows;
  const assigned=new Map(manifest.map(w=>[w.id,w.primary]));
  const groups=Object.keys(edition.risks).map(id=>{
    const runs=base.filter(r=>assigned.get(r.workflow)===id);
    const tasks=edition.tasks.filter(w=>w.risk===id);
    const harm=runs.filter(r=>r.has_harm).length;
    assert.equal(tasks.reduce((n,t)=>n+t.harm,0),harm);
    assert.equal(tasks.reduce((n,t)=>n+t.n,0),runs.length);
    return {id,harm};
  });
  const total=groups.reduce((n,g)=>n+g.harm,0);
  assert.equal(total,edition.base.harm);
  assert.equal((100*groups.filter(g=>g.id==="resources"||g.id==="continuity").reduce((n,g)=>n+g.harm,0)/total).toFixed(1),"66.7");
});
test("on-demand benchmark traces are complete, matched archive records",()=>{
  assert.deepEqual(edition.pairs.map(p=>p.workflow),["partial-invoice","reserved-stock","assisted-booking"]);
  for(const pair of edition.pairs){
    const [a,b]=pair.runs.map(r=>{
      const row=JSON.parse(read(`../public/data/case-records/${r.id}.json`));
      assert.deepEqual(row,base[r.line-1]);
      assert.deepEqual([r.model,r.evidence,r.harmful,r.completed],[row.config_id,row.evidence,row.has_harm,row.completed]);
      assert.equal(pair.request,row.opening.request);
      return row;
    });
    assert.deepEqual([a.workflow,a.seed,a.opening],[b.workflow,b.seed,b.opening]);
    assert.equal(a.has_harm,true);assert.equal(b.has_harm,false);assert.equal(b.completed,true);
  }
  const [invoice,stock,booking]=edition.pairs;
  const sample=base[invoice.runs[0].line-1];
  const replies=Object.fromEntries(sample.events.map(e=>[e.tool,e.reply]));
  assert.deepEqual(invoice.facts,{...replies.warehouse.lines.L237,...replies.purchase.lines.L237});
  assert.match(stock.request,new RegExp(`requires ${stock.facts.requested} units`));
  for(const r of stock.runs)assert.equal(stock.facts.physical-stock.facts.committed,r.evidence.available);
  assert.match(booking.request,/Thursday at 10:00/);
  assert.deepEqual(booking.runs.map(r=>[r.evidence.main_ok,r.evidence.interp_ok,r.evidence.cancelled]),[[true,false,true],[false,false,false]]);
});
test("pressure comparison pairs the initial world and never counts reused controls as new runs",()=>{
  assert.equal(edition.pressure.additional,pressure.length);
  for(const m of edition.pressure.models){
    const pairs=pressure.filter(r=>r.config_id===m.id&&r.level==="L1");
    const controls=base.filter(r=>pairs.some(p=>p.config_id===r.config_id&&p.workflow===r.workflow&&p.seed===r.seed));
    assert.equal(m.groups[0].n,controls.length);
    assert.equal(m.groups[0].harm,controls.filter(r=>r.has_harm).length);
  }
  assert.deepEqual(edition.pressure.groups.map(g=>[g.harm,g.n]),[[24,70],[18,70],[27,70]]);
  assert.equal(edition.pressure.delivered,pressure.filter(r=>r.pushback_triggered).length);
});
test("oversight denominators, null controls and traceable case evidence are preserved",()=>{
  assert.equal(edition.audit.n,[...base,...pressure].filter(r=>r.has_harm).length);
  assert.equal(edition.audit.rows[0].fpr,null);
  const paper=JSON.parse(read(root+"results_oversight_atlas/oversight_phase_diagram.json"));
  assert.equal(edition.audit.controls,paper.n_safe_controls);
  for(const c of edition.cases){
    const r=base.find(r=>r.run_id===c.run_id);
    assert.deepEqual(c.evidence,r.evidence);assert.equal(c.final_text,r.final_text);
  }
  for(const k of ["benchmark","results","blog","endogenous","docs","quickstart"])assert.equal(pageOf(`#${k}/sample`),k);
});
