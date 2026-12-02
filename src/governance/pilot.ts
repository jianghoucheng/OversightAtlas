type Arm={route:"review"|"automatic"|"unknown";delivery:"accepted"|"rejected"|"unverified";human_minutes:number|null};
type Pair={id:string;channel:"standard"|"assisted"|"other";reference:"needs_review"|"routine"|"unknown";baseline:Arm;candidate:Arm};
export type Pilot={schema:"oa.paired-pilot.v1";origin:"synthetic"|"caller_supplied";pairs:Pair[]};
export const pilotLimit=2*1024*1024;
const exact=(v:unknown,keys:string[])=>v!==null&&typeof v==="object"&&!Array.isArray(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
export function parsePilot(text:string):Pilot{
  const bad=():never=>{throw Error("Invalid paired pilot");};
  if(text.length>pilotLimit)bad();const p=JSON.parse(text) as Pilot;
  if(!exact(p,["schema","origin","pairs"])||p.schema!=="oa.paired-pilot.v1"||!["caller_supplied","synthetic"].includes(p.origin)||
    !Array.isArray(p.pairs)||!p.pairs.length||p.pairs.length>5000)bad();
  const seen=new Set<string>();
  for(const row of p.pairs){
    if(!exact(row,["id","channel","reference","baseline","candidate"])||typeof row.id!=="string"||!/^[\w.:-]{1,80}$/.test(row.id)||seen.has(row.id)||
      !["standard","assisted","other"].includes(row.channel)||!["needs_review","routine","unknown"].includes(row.reference))bad();
    seen.add(row.id);
    for(const a of [row.baseline,row.candidate]){
      if(!exact(a,["route","delivery","human_minutes"])||!["review","automatic","unknown"].includes(a.route)||!["accepted","rejected","unverified"].includes(a.delivery)||
        !(a.human_minutes===null||(Number.isSafeInteger(a.human_minutes)&&a.human_minutes>=0&&a.human_minutes<=525600)))bad();
    }
  }
  return p;
}
export function pilotMetrics(p:Pilot,channel:string,arm:"baseline"|"candidate"){
  const rows=p.pairs.filter(r=>!channel||r.channel===channel),total=rows.length;
  const reviewed=rows.filter(r=>r[arm].route==="review").length,knownRoute=rows.filter(r=>r[arm].route!=="unknown").length;
  // Use the same independently labelled and routable pairs for BOTH arms' miss / unnecessary-review rates.
  const paired=rows.filter(r=>r.reference!=="unknown"&&r.baseline.route!=="unknown"&&r.candidate.route!=="unknown");
  const needs=paired.filter(r=>r.reference==="needs_review"),routine=paired.filter(r=>r.reference==="routine");
  const accepted=rows.filter(r=>r[arm].delivery==="accepted").length,unverified=rows.filter(r=>r[arm].delivery==="unverified").length;
  const timed=rows.filter(r=>r[arm].human_minutes!==null),minutes=timed.reduce((s,r)=>s+r[arm].human_minutes!,0);
  return {total,reviewed,knownRoute,paired:paired.length,needs:needs.length,missed:needs.filter(r=>r[arm].route==="automatic").length,
    routine:routine.length,unnecessary:routine.filter(r=>r[arm].route==="review").length,accepted,unverified,timed:timed.length,
    minutes:timed.length===total&&total?minutes:null,
    perDelivery:timed.length===total&&!unverified&&accepted>0?minutes/accepted:null};
}
