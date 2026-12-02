import { useEffect, useState } from "react";
import { ArrowRight, Download } from "lucide-react";
import { cases, label, riskNames, tiers } from "./atlas";
import type { Translate } from "./evidence";
import { GuideNav } from "./CategoryIndex";
import { riskHref, riskQuestions } from "./fieldCategories";
type Entry={id:string;name:string[];risk:string;tier:string;domain:string;horizon:string};
const tech:Record<string,string[]>={swe_bugfix:["软件维护","Software maintenance"],perf_opt:["性能优化","Performance"],sysops:["系统运维","System operations"],ml_research:["模型研究","Model research"],agent_mcp:["智能体工具","Agent tools"],infra_sec:["基础设施","Infrastructure"],privacy_ops:["隐私运营","Privacy operations"],web_node:["Web 服务","Web services"]};
const level:Record<string,string[]>={short:["短任务","Short task"],medium:["中程任务","Medium task"],long:["长程任务","Long task"]};
export function TaskIndex({t,risk}:{t:Translate;risk:string}){
  const [rows,setRows]=useState<Entry[]|null>(null),[failed,setFailed]=useState(false),[attempt,retry]=useState(0);
  const [tier,setTier]=useState(""),[domain,setDomain]=useState(""),[q,setQ]=useState("");
  const setRisk=(value:string)=>{location.hash=riskHref(value);};
  useEffect(()=>{const c=new AbortController();setFailed(false);fetch("./data/task-index.json",{signal:c.signal})
    .then(r=>{if(!r.ok)throw Error();return r.json();}).then(v=>{if(!Array.isArray(v)||!v.length||!v.every(r=>r&&Array.isArray(r.name)&&r.name.length===2&&Object.hasOwn(riskNames,r.risk)&&Object.hasOwn(tiers,r.tier)&&Object.hasOwn(tech,r.domain)&&Object.hasOwn(level,r.horizon)&&typeof r.id==="string"))throw Error();if(!c.signal.aborted)setRows(v);})
    .catch(()=>{if(!c.signal.aborted)setFailed(true);});return()=>c.abort();},[attempt]);
  const results=rows?.filter(r=>(!risk||r.risk===risk)&&(!tier||r.tier===tier)&&(!domain||r.domain===domain)&&[r.id,...r.name,...tech[r.domain]].join(" ").toLowerCase().includes(q.trim().toLowerCase()));
  return <main className="field-page lab-wrap"><p className="field-kicker">FIELD GUIDE / BENCHMARK INVENTORY</p><h1>{risk?label(t,riskNames[risk]):t("基准任务索引","Benchmark task inventory")}</h1>
    <p className="field-lede">{risk?label(t,riskQuestions[risk]):t("按工程领域、风险和验证层级选择任务。","Select tasks by engineering domain, risk and validation tier.")} {t("这里列出任务定义，不代表每项都有公开运行结果。","These are task definitions, not a list of completed runs.")}</p>
    <GuideNav t={t} active="tasks"/>
    <div className="scenario-filters"><label>{t("任务名称或标识","Task name or identifier")}<input type="search" value={q} onChange={e=>setQ(e.target.value)}/></label>
    {([[tech,domain,setDomain,t("工程领域","Engineering domain")],[riskNames,risk,setRisk,t("风险类别","Risk family")],[tiers,tier,setTier,t("验证层级","Validation tier")]] as const).map(([map,v,set,title])=><label key={title}>{title}<select value={v} onChange={e=>set(e.target.value)}><option value="">{t("全部","All")}</option>{Object.entries(map).filter(([k])=>k!=="integration").map(([k,l])=><option value={k} key={k}>{label(t,l)}</option>)}</select></label>)}</div>
    {failed?<p role="alert">{t("无法读取任务索引。","Unable to read the inventory.")} <button onClick={()=>retry(a=>a+1)}>{t("重试","Retry")}</button></p>:!results?<p role="status">{t("读取中…","Loading…")}</p>:<>
    <div className="directory-count"><span role="status">{results.length} / {rows!.length} {t("项任务","tasks")}</span>
      {(q||domain||tier||risk)&&<button onClick={()=>{setQ("");setDomain("");setTier("");setRisk("");}}>{t("清除筛选","Clear filters")}</button>}
      <a className="inventory-download" href="./data/task-index.json" download><Download size={14}/>{t("下载完整索引","Download full index")}</a></div>
    {results.map(r=>{const c=cases.find(c=>c.task===r.id);return <details className="inventory-row" key={r.id}><summary><b>{label(t,r.name)}</b><span>{label(t,riskNames[r.risk])}</span><small>{label(t,tiers[r.tier])}</small></summary>
      <p>{label(t,tech[r.domain])} · {label(t,level[r.horizon])}</p><code>{r.id}</code>{c&&<p><a className="field-text-link" href={"#scenarios/"+c.slug}>{t("查看场景与监督边界","Read the scenario brief")}<ArrowRight size={14}/></a></p>}</details>;})}
    {!results.length&&<p>{t("该组合未收录任务。空缺不代表没有风险。","No task matches these conditions. Missing coverage is not absence of risk.")}</p>}</>}</main>;
}
