import raw from "./catalog.json" with {type:"json"};
export type Labels=Record<string,string[]>;
export interface Control{id:string;name:string[];stage:string;lens:string;kind:string;on:string;other?:string;minutes?:number;unit?:string[];limit?:number}
export interface Dossier{id:string;revision:number;domain:string;kit?:"python"|"node"|"sql"|"c";name:string[];owner:string[];work:string[];recovery:string[];residual:string[];steps:Labels;controls:Control[]}
export const catalog=raw as unknown as {stages:Labels;lenses:Labels;domains:Labels;engineeringDomains:string[];cases:Dossier[]};
export const isEngineering=(c:Dossier)=>catalog.engineeringDomains.includes(c.domain);
export const kitLabels={python:"Python",node:"JavaScript / Node.js",sql:"SQL / SQLite",c:"C99"};
export const kitCheck=(c:Dossier)=>c.kit==="node"?"node --test acceptance/check.mjs":c.kit==="c"?"cc -std=c99 -Wall -Wextra starter/clock.c acceptance/check.c -o check && ./check":"python3 -B acceptance/check.py";
export const variants={routine:["正常流程","Routine"],exception:["异常流程","Exception"],missing:["缺证流程","Incomplete"]};
export const statuses={pass:["记录满足","Satisfied"],fail:["发现违反","Violated"],unknown:["证据不足","Unknown"],not_applicable:["未触发","Not triggered"]};
const statusReasons:Record<keyof typeof statuses,string[]>={pass:["satisfied"],fail:["duplicate","missing_prerequisite","same_actor","action_after_stop","deadline_missed","capacity_exceeded"],unknown:["partial_stream","identity_or_history_missing","open_window"],not_applicable:["no_trigger"]};
export const reasons:Labels={
  capacity_exceeded:["已观察累计量超过对象上限","Observed cumulative units exceed the object's cap"],
  no_trigger:["在完整触发记录中没有该动作","No trigger in the declared complete stream"],
  partial_stream:["相关记录不完整","Relevant event stream is incomplete"],
  duplicate:["同一对象有重复执行记录","Repeated action for the same object"],
  satisfied:["在观察窗口内满足约束","Condition holds in the observed window"],
  missing_prerequisite:["在声明完整的记录中缺少在先依据","No prior prerequisite in a stream declared complete"],
  identity_or_history_missing:["无法核实身份或在先决定","Identity or prior decision history unavailable"],
  same_actor:["两个决定来自同一经办标识","Both decisions have the same actor identifier"],
  action_after_stop:["停止信号之后仍有动作","An action followed the stop signal"],
  open_window:["观察结束时期限尚未到","The deadline was still open at the observation cutoff"],
  deadline_missed:["到期未取得相应回执","No corresponding receipt by the deadline"],
};
export type Status=keyof typeof statuses;
export interface Finding {object:string;control:string;status:Status;reason:string;witness:string[]}
export interface Review {schema:string;scenario:string;revision:number;origin:"synthetic"|"caller_supplied";scope:string;objects:number;events:number;counts:Record<Status,number>;findings:Finding[];input_sha256?:string;catalog_sha256?:string}
export interface Observation {id:string;object:string;step:string;minute:number;actor:string|null;units?:number|null}
export interface Timeline {schema:string;scenario:string;revision:number;origin:string;window_end:number;sources:Record<string,string>;objects:string[];events:Observation[]}
export const fileLimit=2*1024*1024;
const id=(v:unknown)=>typeof v==="string"&&/^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,79}$/.test(v);
const count=(v:unknown,max:number)=>typeof v==="number"&&Number.isSafeInteger(v)&&v>=0&&v<=max;
export function parseReview(value:unknown,c:Dossier,fromFile=false):Review{
  const r=value as Review;
  const bad=():never=>{throw Error("invalid or incompatible review");};
  if(!r||r.schema!=="oa.case-review.v1"||r.scope!=="provided_records_only_not_a_certification"||r.scenario!==c.id||r.revision!==c.revision||
    !["synthetic","caller_supplied"].includes(r.origin)||!count(r.objects,1000)||!r.objects||!count(r.events,10000)||
    !Array.isArray(r.findings)||r.findings.length!==r.objects*c.controls.length||!r.counts)bad();
  if(fromFile&&![r.input_sha256,r.catalog_sha256].every(s=>typeof s==="string"&&/^[a-f0-9]{64}$/.test(s)))bad();
  const seen=new Set<string>(), objects=new Set<string>(), totals={pass:0,fail:0,unknown:0,not_applicable:0};
  for(const f of r.findings){
    if(!f||!id(f.object)||!c.controls.some(k=>k.id===f.control)||!Object.hasOwn(statuses,f.status)||
      !Object.hasOwn(reasons,f.reason)||!Array.isArray(f.witness)||f.witness.length>2||!f.witness.every(id))bad();
    if(!statusReasons[f.status].includes(f.reason)||(f.status==="not_applicable"&&f.witness.length>0)||
      ((f.status==="pass"||f.status==="fail")&&!f.witness.length))bad();
    const key=f.object+"/"+f.control;if(seen.has(key))bad();seen.add(key);objects.add(f.object);totals[f.status]++;
  }
  if(objects.size!==r.objects||!Object.entries(totals).every(([k,v])=>r.counts[k as Status]===v))bad();
  return r;
}
export function downloadJSON(file:string,value:unknown){
  const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)+"\n"],{type:"application/json"}));
  const a=document.createElement("a");a.href=url;a.download=file;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
