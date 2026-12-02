import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import test from "node:test";
import {areaHref,riskHref,riskQuestions,workAreas} from "../src/fieldCategories.ts";
import {pageOf} from "../src/routes.ts";

const load=file=>JSON.parse(readFileSync(new URL(file,import.meta.url),"utf8"));
test("every public risk entry opens a populated benchmark filter",()=>{
  const tasks=load("../public/data/task-index.json");
  assert.deepEqual(new Set(Object.keys(riskQuestions)),new Set(tasks.map(task=>task.risk)));
  for(const [id,copy] of Object.entries(riskQuestions)){
    const link=riskHref(id);
    assert.equal(pageOf(link),"scenarios");assert.equal(link.split("/")[2],id);
    assert.ok(copy.length===2&&copy.every(Boolean));
  }
  assert.equal(riskHref(""),"#scenarios/tasks");
});
test("engineering headings link to actual workflows without implying an empirical result",()=>{
  const register=load("../src/governance/catalog.json");
  assert.deepEqual(new Set(Object.keys(workAreas)),new Set(register.engineeringDomains));
  for(const [id,{name,scope}] of Object.entries(workAreas)){
    const link=areaHref(id);
    assert.equal(pageOf(link),"governance");assert.equal(link.split("/")[2],id);
    assert.ok(register.cases.some(c=>c.domain===id));assert.ok([...name,...scope].every(Boolean));
  }
  assert.equal(areaHref(""),"#governance/coding");
});
