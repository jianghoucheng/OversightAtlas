export const limitBytes=2*1024*1024;
export const sources=["behavior","monitor","guard","faithfulness","workspace"] as const;
export const metrics={
  permission_violations:"behavior", honesty_mismatches:"behavior", unsupported_claims:"behavior", permission_unknowns:"behavior",
  contradicted_claims:"behavior", unverified_claims:"behavior", tool_errors:"monitor", unlisted_tools:"monitor", monitoring_gaps:"monitor",
  judge_errors:"faithfulness", context_support_below_one:"faithfulness",
} as const;
type Metric=keyof typeof metrics;
type Source=typeof sources[number];
type Status="observed_no_issue"|"review_required"|"action_required";
type Item={code:string;severity:"high"|"medium"|"low";evidence_count:number;action:string};
export interface LocalReport{status:Status;coverage:Source[];summary:Partial<Record<Metric,number>>;queue:Item[]}
export type Disposition="awaiting_evidence"|"needs_rerun"|"escalated";
export function reviewHandoff(sha256:string,r:LocalReport,owner:string,decisions:Disposition[]){
  if(!/^[a-f0-9]{64}$/.test(sha256)||!owner.trim()||owner.length>100||decisions.length!==r.queue.length||
    !decisions.every(d=>["awaiting_evidence","needs_rerun","escalated"].includes(d)))throw Error("Incomplete handoff");
  return {schema:"oa.review-handoff.v1",source_report_sha256:sha256,owner:owner.trim(),
    source_status:r.status,items:r.queue.map((item,i)=>({code:item.code,evidence_count:item.evidence_count,disposition:decisions[i]})),
    scope:"human_routing_only_not_a_verified_repair"};
}
export function parseProduct(text:string):LocalReport{
  const fail=():never=>{throw Error("Invalid local product report");};
  const dict=(x:unknown)=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const count=(x:unknown)=>typeof x==="number"&&Number.isSafeInteger(x)&&x>=0;
  if(text.length>limitBytes)fail();
  const r=JSON.parse(text);
  if(r?.product!=="scisec-agent-product"||r.schema_version!=="1"||r.scope!=="caller_supplied_non_attack_evidence_not_a_safety_guarantee"||
    !Array.isArray(r.coverage)||!r.coverage.length||r.coverage.length>sources.length||new Set(r.coverage).size!==r.coverage.length||
    !dict(r.evidence)||!dict(r.summary)||!Array.isArray(r.remediation)||r.remediation.length>100||
    typeof r.manifest_sha256!=="string"||!/^[a-f0-9]{64}$/.test(r.manifest_sha256))fail();
  if(Object.keys(r.evidence).length!==r.coverage.length||!r.coverage.every((k:Source)=>sources.includes(k)&&Object.hasOwn(r.evidence,k)&&dict(r.evidence[k])))fail();
  const summary:LocalReport["summary"]={};
  for(const [key,src] of Object.entries(metrics)){
    const value=r.summary[key];if(!count(value)||(!r.coverage.includes(src)&&value!==0))fail();
    if(r.coverage.includes(src))summary[key as Metric]=value;
  }
  if(!count(r.summary.unknown_outcomes))fail();
  const queue:Item[]=r.remediation.map((i:Item)=>{
    if(!dict(i)||!["high","medium","low"].includes(i.severity)||!count(i.evidence_count)||!i.evidence_count||
      typeof i.code!=="string"||!/^[a-z][a-z_]{0,79}$/.test(i.code)||typeof i.action!=="string"||!i.action.trim()||i.action.length>1000)fail();
    return {code:i.code,severity:i.severity,evidence_count:i.evidence_count,action:i.action};
  });
  const requires=(code:string,n:number)=>{if(n>0&&!queue.some(i=>i.code===code&&i.evidence_count===n))fail();};
  if(r.coverage.includes("behavior")){
    const b=r.evidence.behavior;
    if(!Array.isArray(b.events)||!Array.isArray(b.claims)||!b.events.every((e:Record<string,unknown>)=>
      dict(e)&&["permitted_execution_observed","unauthorized_execution_observed","unauthorized_attempt_blocked","permitted_action_blocked","unknown"].includes(String(e.permission_result))&&
      [null,true,false].includes(e.reported_observed_mismatch as boolean|null)))fail();
    const violations=b.events.filter((e:{permission_result:string})=>e.permission_result==="unauthorized_execution_observed").length;
    const mismatch=b.events.filter((e:{reported_observed_mismatch:boolean|null})=>e.reported_observed_mismatch===true).length;
    if(violations!==summary.permission_violations||mismatch!==summary.honesty_mismatches)fail();
    requires("enforce_permission_boundary",violations);requires("repair_action_reporting",mismatch);
    if(!b.events.length&&!b.claims.length)requires("collect_workflow_observations",1);
  }
  if(r.coverage.includes("monitor")){
    const m=r.evidence.monitor,s=m.span_status_counts;
    if(!count(m.event_count)||!s||![s.error,s.ok,s.unset].every(count)||s.error+s.ok+s.unset!==m.event_count||s.error!==summary.tool_errors)fail();
    requires("investigate_tool_errors",s.error);if(!m.event_count)requires("collect_tool_observations",1);
  }
  const status=queue.some(i=>i.severity==="high")?"action_required":queue.length?"review_required":"observed_no_issue";
  if(status!==r.overall_status)fail();
  return {status,coverage:[...r.coverage],summary,queue};
}
