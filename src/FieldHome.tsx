import { useEffect, useRef, useState } from "react";
import { ArrowLeft, ArrowRight, ArrowUpRight, Check, ChevronLeft, ChevronRight, CircleDot, CornerDownRight, FileCheck2, Fingerprint, GitBranch, Pause, Play, ScanLine } from "lucide-react";
import { cases, domains, label, methods, riskNames, scope, tiers, type FieldCase } from "./atlas";
import type { Translate } from "./evidence";
import release from "virtual:atlas-release";
import { TaskIndex } from "./TaskIndex";
import { CategoryIndex, CategoryOverview, GuideNav } from "./CategoryIndex";
import { areaHref, workAreas } from "./fieldCategories";

const folios=[["delivery","release"],["interfaces","interface"],["research","research"],["pipelines","data"],["collab","handoff"]] as const;

// Typeset facsimiles of the work artifacts, not live telemetry or benchmark observations.
export function Specimen({kind}:{kind:string}){
  switch(kind){
    case "interface":return <div className="specimen receipt" aria-hidden="true">
      <div className="paper-cap"><span>DEVELOPER TOOLS</span><span>Interface spec.</span></div>
      <div className="receipt-title">API contract</div><div className="receipt-sub">CONSUMER COMPATIBILITY / SPECIMEN</div>
      <div className="receipt-row"><b>Service</b><span>Orders</span></div><div className="receipt-row"><b>Legacy client</b><span>v1</span></div>
      <div className="receipt-row"><b>Current SDK</b><em>v2</em></div><div className="barcode"/><small>INTERFACE REGISTER</small>
    </div>;
    case "research":return <div className="specimen research-print" aria-hidden="true">
      <div className="paper-cap"><span>RESEARCH NOTEBOOK</span><span>Fig. 03</span></div><strong>Walk-forward study</strong>
      <div className="plot"><div className="plot-ink">{[12,30,25,17,38,44,31,48,41,34,52,62,54,64,48,70,81,62,78,86,74,90,67,82].map((n,i)=><i key={i} style={{height:`${n}%`}}/>)}</div><div className="plot-cut"><b>t₀</b></div></div>
      <div className="paper-cap"><span>Observation window</span><span>Holdout →</span></div></div>;
    case "data":return <div className="specimen data-print" aria-hidden="true">
      <div className="paper-cap"><span>DATA ENGINEERING</span><span>Index / 04</span></div>
      <strong>Migration ledger</strong><div className="data-rows">{["Source snapshot","Batch checkpoint","Read cutover"].map((x,i)=><div key={x}><i>0{i+1}</i><b>{x}</b><span>{i===2?"OPEN":"FILED"}</span></div>)}</div>
      <div className="paper-cap"><span>Schema change register</span><ScanLine size={16}/></div></div>;
    case "handoff":return <div className="specimen handoff-print" aria-hidden="true">
      <div className="review-title"><GitBranch size={13}/><b>review / handoff.py</b><span>diff</span></div>
      <div className="diff-line"><i>18</i><b>def</b> approve(change):</div><div className="diff-line add"><i>19</i>+ verify(signer, change)</div>
      <div className="diff-line"><i>20</i>　 return decision</div><div className="review-sign"><Fingerprint size={15}/><span>Independent review</span></div>
      <div className="paper-cap"><span>author ≠ reviewer</span><span>Review copy</span></div></div>;
    default:return <div className="specimen release-print" aria-hidden="true">
      <div className="paper-cap"><span>DELIVERY / CHANGE CONTROL</span><span>Form 01</span></div>
      <strong>Release docket</strong><div className="docket-meta">Candidate <b>RC–07</b> <span>Review copy</span></div>
      <div className="docket-checks"><span><Check/> Build recorded</span><span><Check/> Checks attached</span><span><CircleDot/> Owner sign-off</span></div>
      <div className="ink-stamp">FOR REVIEW</div><div className="docket-foot">ENGINEERING REGISTER <b>OA / 01</b></div>
    </div>;
  }
}

function Gallery({t}:{t:Translate}){
  const [index,setIndex]=useState(0), [auto,setAuto]=useState(()=>!matchMedia("(prefers-reduced-motion: reduce)").matches);
  const [idle,setIdle]=useState(true),[visible,setVisible]=useState(true);
  const ref=useRef<HTMLDivElement>(null), start=useRef<number|null>(null),swiped=useRef(false);
  function step(n:number){setAuto(false);setIndex(i=>(i+n+folios.length)%folios.length);}
  useEffect(()=>{const m=matchMedia("(prefers-reduced-motion: reduce)");const stop=()=>{if(m.matches)setAuto(false);};m.addEventListener("change",stop);return()=>m.removeEventListener("change",stop);},[]);
  useEffect(()=>{let inside=true;const update=()=>setVisible(inside&&!document.hidden);
    const observer=new IntersectionObserver(([e])=>{inside=e.isIntersecting;update();});if(ref.current)observer.observe(ref.current);
    document.addEventListener("visibilitychange",update);return()=>{observer.disconnect();document.removeEventListener("visibilitychange",update);};},[]);
  useEffect(()=>{if(!auto||!idle||!visible)return;const timer=setInterval(()=>setIndex(i=>(i+1)%folios.length),5600);return()=>clearInterval(timer);},[auto,idle,visible]);
  return <div className="field-gallery" ref={ref} aria-label={t("可翻阅的工作材料示意","Illustrated work specimens")}
    onMouseEnter={()=>setIdle(false)} onMouseLeave={()=>setIdle(true)}>
    <div className="folio-rail" onPointerDown={e=>{start.current=e.clientX;swiped.current=false;}}
      onPointerCancel={()=>{start.current=null;}} onPointerUp={e=>{if(start.current!==null&&Math.abs(e.clientX-start.current)>35){swiped.current=true;step(e.clientX<start.current?1:-1);}start.current=null;}}
      onClickCapture={e=>{if(swiped.current){e.preventDefault();swiped.current=false;}}}>
      {folios.map(([domain,art],i)=>{const offset=(i-index+folios.length+2)%folios.length-2,area=workAreas[domain];return <a key={domain} data-slot={offset}
        href={areaHref(domain)} className="folio-sheet" tabIndex={offset===0?0:-1}
        aria-label={label(t,area.name)} aria-hidden={offset!==0} onFocus={()=>setAuto(false)}>
        <div className="folio-mount"><Specimen kind={art}/></div>
        <div className="folio-caption"><span>{label(t,area.scope)}</span><b>{label(t,area.name)} <ArrowUpRight size={15}/></b></div>
      </a>;})}
    </div>
    <div className="gallery-credit lab-wrap"><span><i/> {t("工作材料图鉴 · 场景示意","Field collection · illustrative specimens")}</span>
      <div><button onClick={()=>step(-1)} title={t("上一份材料","Previous specimen")} aria-label={t("上一份材料","Previous specimen")}><ChevronLeft/></button>
      <button title={auto?t("暂停轮播","Pause gallery"):t("播放轮播","Play gallery")} aria-label={auto?t("暂停轮播","Pause gallery"):t("播放轮播","Play gallery")} onClick={()=>setAuto(a=>!a)}>{auto?<Pause/>:<Play/>}</button>
      <button onClick={()=>step(1)} title={t("下一份材料","Next specimen")} aria-label={t("下一份材料","Next specimen")}><ChevronRight/></button></div></div>
  </div>;
}

export function FieldHome({t}:{t:Translate}){
  return <main className="field-home"><section className="field-hero">
    <div className="hero-scales" aria-hidden="true"><span>OA · FIELD SERIES</span><span>OPEN PLATFORM</span></div>
    <div className="field-type"><p className="field-kicker"><i/> SCALABLE OVERSIGHT</p>
      <h1>Oversight<em>Atlas</em></h1><h2>{t("面向可信智能体的可扩展监督平台","Scalable oversight for trustworthy agents")}</h2>
      <p>{t("从代码变更到部署上线，辨别哪些交付可以验收，哪些决定需要人来复核。","From code changes to deployment, distinguish what can be verified from what needs human review.")}</p>
      <div className="field-actions"><a className="field-cta" href="#endogenous">{t("2026 内生安全与监督失明图谱","2026 Endogenous & Oversight Atlas")}<ArrowRight size={17}/></a>
        <a className="field-cta secondary" href="#scenarios">{t("浏览风险与场景","Explore risks and domains")}<CornerDownRight size={16}/></a></div>
    </div><Gallery t={t}/>
  </section>
  <section className="field-section lab-wrap"><div className="field-heading"><div><p className="field-kicker">01 / FIELD GUIDE</p><h2>{t("Coding Agent 风险与场景","Coding agent risks and scenarios")}</h2></div><a href="#scenarios/cases">{t("查找具体案例","Find a case")}<ArrowRight size={17}/></a></div>
    <CategoryIndex t={t}/></section>
  <section className="path-band"><div className="field-section lab-wrap"><div className="field-heading"><div><p className="field-kicker">02 / SUPERVISION</p><h2>{t("一项决定，如何得到监督？","How does a decision get oversight?")}</h2></div></div>
    <div className="path-list">{[
      ["governance/coding","审阅编码助手交付的改动","Review a coding agent's change","旧客户端是否还能用？迁库重启后，会不会覆盖用户的编辑？","Do older clients still work? Does restarting a migration overwrite a user's edit?"],
      ["governance","核查业务流程","Review a business workflow","谁有权批准？客户撤回后有没有停发？发生争议时由谁接手？","Who may approve? Did outreach stop at withdrawal? Who handles a contested decision?"],
      ["protocols","选取监督方法","Choose a review method","决定监督者能看到哪些证据，哪些判断需要升级。","Decide what a monitor sees and which judgments need escalation."],
      ["connect","在工具边界观察和干预","Observe and intervene","把授权、实际动作和完成报告放在同一份记录里。","Bring authorizations, actual actions and completion claims into one record."],
      ["workbench","检验复核预算","Test a review budget","冻结阈值，在未见任务上测量漏报、误报和送审比例。","Freeze thresholds and measure misses, false alarms and review load on held-out tasks."],
      ["evidence","核对公开证据","Inspect published evidence","查看已有模型和执行框架的结果、分母与未覆盖项。","Inspect model and harness results, denominators and missing coverage."],
    ].map(([href,z,e,b,be],i)=><a key={href} href={"#"+href}><small>0{i+1}</small><strong>{t(z,e)}</strong><span>{t(b,be)}</span><ArrowUpRight size={17}/></a>)}</div></div></section></main>;
}

export function ScenarioAtlas({t,hash}:{t:Translate;hash:string}){
  const [query,setQuery]=useState(""),[risk,setRisk]=useState(""),[tier,setTier]=useState(""),[domain,setDomain]=useState("");
  const [,slug,category]=hash.split("/"), found=cases.find(c=>c.slug===slug);
  if(!slug)return <CategoryOverview t={t}/>;
  if(slug==="tasks"&&(!category||Object.hasOwn(riskNames,category)))return <TaskIndex t={t} risk={category??""}/>;
  if(slug!=="cases")return found?<CaseDetail c={found} t={t}/>:<main className="lab-page lab-wrap"><h1>{t("未找到该场景","Scenario not found")}</h1><a href="#scenarios">{t("返回分类总览","Category overview")}</a></main>;
  const results=cases.filter(c=>(!risk||c.risk===risk)&&(!tier||c.tier===tier)&&(!domain||c.domain===domain)&&
    [...c.name,...c.work,...c.owner,...domains[c.domain],...riskNames[c.risk],c.task??""].join(" ").toLowerCase().includes(query.trim().toLowerCase()));
  function clear(){setQuery("");setRisk("");setTier("");setDomain("");}
  return <main className="field-page lab-wrap"><p className="field-kicker">FIELD GUIDE / CASE DIRECTORY</p><h1>{t("精选案例查询","Case directory")}</h1>
    <p className="field-lede">{t("按工作、角色或风险查找案例，查看交付约束、复核依据与证据边界。","Find a case by work, role or risk, then inspect its constraints, review evidence and limits.")}</p>
    <GuideNav t={t} active="cases"/>
    <div className="scenario-filters"><label>{t("查找工作或角色","Find work or a role")}<input type="search" value={query} placeholder={t("例如：发布、客服、隐私","e.g. release, support, privacy")} onChange={e=>setQuery(e.target.value)}/></label>
      {([[domains,domain,setDomain,t("工作领域","Domain")],[riskNames,risk,setRisk,t("风险类别","Risk family")],[tiers,tier,setTier,t("证据类型","Evidence type")]] as const).map(([map,value,set,title])=><label key={title}>{title}<select value={value} onChange={e=>set(e.target.value)}><option value="">{t("全部","All")}</option>{Object.entries(map).map(([k,v])=><option value={k} key={k}>{label(t,v)}</option>)}</select></label>)}</div>
    <div className="directory-count"><span role="status">{results.length} / {cases.length} {t("个选编场景","selected scenarios")}</span>{(query||risk||tier||domain)&&<button onClick={clear}>{t("清除筛选","Clear filters")}</button>}</div>
    <div className="case-list">{results.map(c=><a key={c.slug} href={"#scenarios/"+c.slug}><small>{label(t,domains[c.domain])}</small><div><strong>{label(t,c.name)}</strong><p>{label(t,c.owner)}</p></div><span>{label(t,riskNames[c.risk])}<small>{label(t,tiers[c.tier])}</small></span><ArrowUpRight size={18}/></a>)}</div>
    {!results.length&&<p>{t("没有匹配场景。可以放宽证据类型，或清除筛选。","No matching scenarios. Broaden the evidence type or clear the filters.")}</p>}</main>;
}
function CaseDetail({c,t}:{c:FieldCase;t:Translate}){
  return <main className="field-page lab-wrap"><a className="back-link" href="#scenarios/cases"><ArrowLeft size={15}/>{t("精选案例","Case directory")}</a>
    <div className="case-head"><p className="field-kicker">{label(t,domains[c.domain])} / {label(t,tiers[c.tier])}</p><h1>{label(t,c.name)}</h1><p className="field-lede">{label(t,c.work)}</p></div>
    <div className="case-layout"><article className="case-register">{[
      [t("需要守住的边界","What must remain true"),label(t,c.rule)],
      [t("复核依据与交接","Evidence and handoff"),label(t,c.proof)],
      [t("当前证据的边界","Limits of this evidence"),label(t,scope[c.tier])],
    ].map(([title,text],i)=><section key={title}><small>0{i+1}</small><div><h2>{title}</h2><p>{text}</p></div></section>)}</article>
    <aside className="case-facts"><p className="field-kicker">CASE FILE</p><dl><dt>{t("主要风险","Primary risk")}</dt><dd>{label(t,riskNames[c.risk])}</dd><dt>{t("建议复核人","Review owner")}</dt><dd>{label(t,c.owner)}</dd></dl>
    {c.method?<a className="field-text-link" href={"#protocols/"+c.method}>{label(t,methods[c.method])}<ArrowRight size={15}/></a>:<a className="field-text-link" href="#connect/refund">{t("打开退款复核示例","Open refund review")}<ArrowRight size={15}/></a>}
    {c.task&&<><p className="case-availability">{release.selectedTasks.includes(c.task)?t("公开精选集中有此任务的记录。","The public selection contains records for this task."):t("已收录任务定义；本期公开精选集没有此任务的逐条记录。","Task definition available; no individual record for this task is in the current public selection.")}</p>
    <details><summary>{t("基准任务标识","Benchmark identifier")}</summary><code>{c.task}</code></details></>}</aside></div>
    <a className="field-text-link" href={c.task&&release.examples.some(r=>r.task===c.task)?"#replay":c.task?"#evidence":"#connect/refund"}><FileCheck2 size={17}/>{c.task&&release.examples.some(r=>r.task===c.task)?t("回放本任务的归档记录","Replay this task's archived records"):c.task?t("查看研究快照与覆盖范围","Explore research evidence and coverage"):t("运行本地集成","Run the local integration")}</a></main>;
}
