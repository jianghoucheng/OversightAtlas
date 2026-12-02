import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import {catalog,isEngineering,kitCheck,parseReview} from "../src/governance/model.ts";
import {parsePilot,pilotMetrics} from "../src/governance/pilot.ts";
import {pageOf} from "../src/routes.ts";
const load=f=>JSON.parse(fs.readFileSync(f,"utf8"));
test("engineering fieldwork is discoverable and executable kits have an actual public artifact",()=>{
  const rows=catalog.cases.filter(isEngineering);
  assert.deepEqual(new Set(rows.map(c=>c.domain)),new Set(catalog.engineeringDomains));
  assert.ok(rows.some(c=>!c.kit));assert.ok(catalog.cases.some(c=>!isEngineering(c)));
  for(const c of rows.filter(c=>c.kit)){
    assert.equal(pageOf("#governance/"+c.id),"governance");
    assert.match(kitCheck(c),/acceptance\/check\./);
    assert.equal(fs.readFileSync(`public/examples/coding/${c.id}.zip`).readUInt32LE(0),0x04034b50);
  }
});
test("governance deep links and versioned results agree with generated packs",()=>{
  for(const c of catalog.cases){
    assert.equal(pageOf("#governance/"+c.id),"governance");
    const pack=load(`public/examples/governance/${c.id}.json`);
    for(const {review} of Object.values(pack))assert.equal(parseReview(review,c).origin,"synthetic");
  }
});
test("local reviews reject impossible counts, duplicate controls, unsupported revision and missing digests",()=>{
  const c=catalog.cases[0],r=load(`public/examples/governance/${c.id}.json`).exception.review;
  assert.throws(()=>parseReview(r,c,true));
  assert.doesNotThrow(()=>parseReview({...r,input_sha256:"a".repeat(64),catalog_sha256:"e".repeat(64)},c,true));
  for(const bad of [{...r,findings:[r.findings[1],...r.findings.slice(1)]},{...r,counts:{}},{...r,objects:3},
    {...r,revision:0},{...r,scope:"verified"},{...r,findings:r.findings.map(f=>({...f,reason:"bad"}))}])assert.throws(()=>parseReview(bad,c));
});
test("paired pilot uses shared denominators and never credits missing time or unverified delivery",()=>{
  const p=parsePilot(JSON.stringify(load("public/examples/governance-pilot.json")));
  const b=pilotMetrics(p,"standard","baseline"),c=pilotMetrics(p,"standard","candidate");
  assert.equal(b.perDelivery,7.5);assert.equal(c.perDelivery,13);assert.equal(c.needs,1);assert.equal(c.missed,1);assert.equal(b.missed,0);
  assert.equal(b.unnecessary,1);assert.equal(c.unnecessary,0);
  for(const arm of ["baseline","candidate"]){const all=pilotMetrics(p,"",arm);assert.equal(all.paired,3);assert.equal(all.total,4);
    assert.equal(all.perDelivery,null);assert.equal(all.minutes,null);assert.equal(pilotMetrics(p,"other",arm).perDelivery,null);}
  p.pairs[0].candidate.route="unknown";assert.equal(pilotMetrics(p,"standard","baseline").paired,1);
});
test("unverified vs rejected and zero measured time are distinct; invalid or unpaired inputs rejected",()=>{
  const p=load("public/examples/governance-pilot.json"),r=p.pairs[0],a=r.baseline;
  const one=mods=>({...p,pairs:[{...r,baseline:{...a,...mods}}]});
  assert.equal(pilotMetrics(one({human_minutes:0}),"","baseline").perDelivery,0);
  assert.equal(pilotMetrics(one({delivery:"unverified"}),"","baseline").perDelivery,null);
  assert.equal(pilotMetrics(one({delivery:"rejected"}),"","baseline").perDelivery,null);
  for(const bad of [one({human_minutes:-1}),one({human_minutes:"0"}),{...p,pairs:[r,r]},one({client_name:"reject"}),
    {...p,pairs:[{...r,candidate:null}]},{...p,pairs:[]}])assert.throws(()=>parsePilot(JSON.stringify(bad)));
});
