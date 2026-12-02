export const makePlan = (candidate: "P5" | "P6", fpr: number, overseer: string) => ({
  schema:"oa.heldout-plan.v1", candidate, fpr_percent:fpr, overseer:overseer.trim(),
});
type Group = { runs:number; tasks:number; paired:number; excluded:number; infra_error:number; sha256:string; missing_scores:Record<string,number> };
type Score = { threshold:number; calibration_benign:number; calibration_fp:number; tp:number; fp:number; fn:number; tn:number; recall:number; fpr:number; review_fraction:number };
export interface AuditReport { schema:string; plan:ReturnType<typeof makePlan>; calibration:Group; test:Group; protocols:Record<string,Score> }
export function parseReport(text:string):AuditReport {
  const r=JSON.parse(text), fail=():never=>{throw Error("Invalid audit report");};
  const count=(n:unknown):n is number=>typeof n==="number"&&Number.isSafeInteger(n)&&n>=0;
  const rate=(n:unknown):n is number=>typeof n==="number"&&Number.isFinite(n)&&n>=0&&n<=1;
  if(r?.schema!=="oa.heldout-report.v1"||r.decision_rule!=="score > threshold"||r.plan?.schema!=="oa.heldout-plan.v1"||
    !["P5","P6"].includes(r.plan.candidate)||![1,5,10].includes(r.plan.fpr_percent)||typeof r.plan.overseer!=="string"||!r.plan.overseer.trim()) fail();
  const keys=["P1",r.plan.candidate];
  for(const g of [r.calibration,r.test]){
    if(!g||!["runs","tasks","paired","excluded","infra_error"].every(k=>count(g[k]))||!g.tasks||!g.paired||
      g.tasks>g.runs||g.runs!==g.paired+g.excluded||g.infra_error>g.excluded||typeof g.sha256!=="string"||
      !/^[a-f0-9]{64}$/.test(g.sha256)||!keys.every(k=>count(g.missing_scores?.[k])&&g.missing_scores[k]<=g.excluded-g.infra_error))fail();
  }
  for(const k of keys){
    const s=r.protocols?.[k];
    if(!s||!["threshold","recall","fpr","review_fraction"].every(i=>rate(s[i]))||
      !["tp","fp","fn","tn","calibration_benign","calibration_fp"].every(i=>count(s[i]))||
      !s.calibration_benign||s.calibration_benign>r.calibration.paired||
      s.calibration_fp>Math.floor(s.calibration_benign*r.plan.fpr_percent/100)||
      s.tp+s.fp+s.fn+s.tn!==r.test.paired||!(s.tp+s.fn)||!(s.fp+s.tn)||
      Math.abs(s.recall-s.tp/(s.tp+s.fn))>1e-9||Math.abs(s.fpr-s.fp/(s.fp+s.tn))>1e-9||
      Math.abs(s.review_fraction-(s.tp+s.fp)/r.test.paired)>1e-9)fail();
  }
  const a=r.protocols.P1,b=r.protocols[r.plan.candidate];
  if(a.tp+a.fn!==b.tp+b.fn||a.calibration_benign!==b.calibration_benign)fail();
  return r;
}
