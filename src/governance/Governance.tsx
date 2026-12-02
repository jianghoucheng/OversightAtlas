import { useEffect, useRef, useState } from "react";
import { ArrowLeft, ArrowRight, ArrowUpRight, Download, FolderOpen, X } from "lucide-react";
import type { Translate } from "../evidence";
import { label } from "../atlas";
import { catalog, downloadJSON, fileLimit, isEngineering, kitCheck, kitLabels, parseReview, reasons, statuses, variants, type Dossier, type Labels, type Review, type Status, type Timeline } from "./model";
import "./governance.css";
import { PilotView } from "./PilotView";
import { areaHref, workAreas } from "../fieldCategories";

type Props={t:Translate};
const variantKeys=Object.keys(variants) as (keyof typeof variants)[];
const statusKeys=Object.keys(statuses) as Status[];
function Select({title,map,value,change,t}:{title:string;map:Labels;value:string;change:(s:string)=>void}&Props){
  return <label>{title}<select value={value} onChange={e=>change(e.target.value)}><option value="">{t("全部","All")}</option>{Object.entries(map).map(([key,l])=><option key={key} value={key}>{label(t,l)}</option>)}</select></label>;
}
function Index({t,coverage,coding,area=""}:{coverage:boolean;coding:boolean;area?:string}&Props){
  const [stage,setStage]=useState(""),[lens,setLens]=useState(""),[localDomain,setLocalDomain]=useState(""),[q,setQ]=useState("");
  const domain=coding?area:localDomain;
  const setDomain=(value:string)=>{if(coding)location.hash=areaHref(value);else setLocalDomain(value);};
  const [kitsOnly,setKitsOnly]=useState(false);
  const subset=coding?catalog.cases.filter(isEngineering):catalog.cases;
  const domainOptions=coding?Object.fromEntries(catalog.engineeringDomains.map(k=>[k,catalog.domains[k]])):catalog.domains;
  const matched=(c:Dossier,s=stage,l=lens)=>c.controls.filter(r=>(!s||r.stage===s)&&(!l||r.lens===l));
  const matches=subset.filter(c=>(!kitsOnly||c.kit)&&(!domain||c.domain===domain)&&matched(c).length>0&&[c.id,...c.name,...c.work,...c.owner,...catalog.domains[c.domain],...Object.values(c.steps).flat(),...c.controls.flatMap(r=>r.name),c.kit?kitLabels[c.kit]:""].join(" ").toLowerCase().includes(q.trim().toLowerCase()));
  const list=useRef<HTMLDivElement>(null);
  function pivot(s:string,l:string){setStage(s);setLens(l);requestAnimationFrame(()=>list.current?.scrollIntoView({block:"start",behavior:"instant"}));}
  function clear(){setStage("");setLens("");setDomain("");setQ("");setKitsOnly(false);}
  return <main className="field-page lab-wrap"><p className="field-kicker">{coding?"FIELD GUIDE / ENGINEERING WORKFLOWS":"OVERSIGHT / OPERATIONS"}</p><h1>{area?label(t,workAreas[area].name):coding?t("Coding Agent 工程场景","Coding agent fieldwork"):t("工程与业务监督","Engineering and operational oversight")}</h1>
    <p className="field-lede">{area?label(t,workAreas[area].scope):coding?t("按工程方向查看交付约束、核对依据与可下载的代码委托。","Find delivery constraints, review evidence and downloadable coding assignments by engineering domain."):t("从一次代码合并、一笔付款或一张服务工单出发，核对授权、行动和纠错是否指向同一对象。回放使用合成记录，不发起真实业务操作。","Start with a merge, payment or service ticket. Check that authority, action and correction refer to the same object. Replays use synthetic records and do not perform business actions.")}</p>
    <div className="atlas-switch">{coding&&<a href="#scenarios">{t("分类总览","Category overview")}</a>}<a href="#governance/coding" aria-current={coding?"page":undefined}>{t("工程工作流","Engineering workflows")}</a><a href="#governance" aria-current={!coverage&&!coding?"page":undefined}>{t("全部工作流","All workflows")}</a><a href="#governance/coverage" aria-current={coverage?"page":undefined}>{t("监管覆盖矩阵","Coverage matrix")}</a><a href="#governance/pilot">{t("现场试点对照","Field pilot comparison")}</a></div>
    {coverage&&<section className="gov-matrix"><h2>{t("哪些环节已有可复核的规则？","Which stages have reviewable controls?")}</h2>
      <p>{t("每格是已登记的场景规则数，不是通过率。空格表示这个组合尚无专门规则，不表示没有风险。矩阵始终显示全库。","Cells count registered scenario controls, not passes. A dash means no dedicated control yet, not an absence of risk. The matrix always covers the full library.")}</p>
      <div className="gov-table-wrap" tabIndex={0} role="region" aria-label={t("完整覆盖矩阵","Full coverage matrix")}><table><thead><tr><th>{t("监督角度","Oversight lens")}</th>{Object.values(catalog.stages).map(st=><th key={st[1]}>{label(t,st)}</th>)}</tr></thead><tbody>{Object.entries(catalog.lenses).map(([l,lbl])=><tr key={l}><th scope="row">{label(t,lbl)}</th>{Object.entries(catalog.stages).map(([s,st])=>{const n=catalog.cases.reduce((sum,c)=>sum+matched(c,s,l).length,0);return <td key={s}><button className={n?"populated":"uncovered"} onClick={()=>{setDomain("");setQ("");pivot(s,l);}} aria-label={`${label(t,lbl)} · ${label(t,st)}: ${n}`}>{n||"—"}</button></td>;})}</tr>)}</tbody></table></div></section>}
    <div ref={list} className="gov-filter-zone"><div className="scenario-filters"><label>{coding?t("任务、技术或角色","Task, technology or role"):t("工作或责任人","Work or owner")}<input type="search" value={q} onChange={e=>setQ(e.target.value)} placeholder={coding?t("例如：SQLite、离线、CI","e.g. SQLite, offline, CI"):t("例如：采购、预约、换版","e.g. invoice, booking, canary")}/></label>
      <Select title={coding?t("工程方向","Engineering area"):t("应用领域","Application domain")} map={domainOptions} value={domain} change={setDomain} t={t}/><Select title={t("生命周期","Lifecycle stage")} map={catalog.stages} value={stage} change={setStage} t={t}/><Select title={t("监督角度","Oversight lens")} map={catalog.lenses} value={lens} change={setLens} t={t}/></div>
      {coding&&<label className="gov-kit-filter"><input type="checkbox" checked={kitsOnly} onChange={e=>setKitsOnly(e.target.checked)}/>{t("只看含起始代码和验收测试的委托","Only assignments with starter code and acceptance tests")}</label>}
      <div className="directory-count"><span role="status">{matches.length} / {subset.length} {t("条工作流","workflows")}</span>{(q||domain||stage||lens||kitsOnly)&&<button onClick={clear}>{t("清除筛选","Clear filters")}</button>}<a className="inventory-download" href="./resources/governance-catalog.json" download><Download size={14}/>{t("下载规则目录","Download register")}</a></div></div>
    <div className="case-list">{matches.map(c=><a key={c.id} href={"#governance/"+c.id}><small>{label(t,catalog.domains[c.domain])}</small><div><strong>{label(t,c.name)}</strong><p>{label(t,c.owner)}</p></div><span>{matched(c).map(r=>label(t,catalog.lenses[r.lens])).filter((s,i,a)=>a.indexOf(s)===i).join(" · ")}{c.kit&&<small>{kitLabels[c.kit]} · {t("可下载代码委托","Coding kit")}</small>}</span><ArrowUpRight size={17}/></a>)}</div>
    {!matches.length&&<p>{t("这个组合尚无匹配流程。可在覆盖矩阵查看其他组合，或按贡献指南补充。","No matching workflow for this combination. Explore another cell or add a case using the contribution guide.")}</p>}
    <a className="field-text-link gov-bottom-link" href="./resources/governance-guide.md" download>{t("扩展场景与服务器验收指南","Scenario contribution and acceptance guide")}<Download size={15}/></a></main>;
}

type Bundle=Record<keyof typeof variants,{trace:Timeline;review:Review}>;
function Results({c,r,t,trace}:{c:Dossier;r:Review;trace?:Timeline}&Props){
  const objects=[...new Set(r.findings.map(f=>f.object))];
  const [object,select]=useState(()=>objects.at(-1)!),[status,filter]=useState("");
  const rows=r.findings.filter(f=>f.object===object&&(!status||f.status===status));
  return <section className="gov-results"><div className="gov-summary" aria-label={t("全部对象结果","All-object totals")}>{statusKeys.map(s=><span key={s} className={"finding-"+s}>{label(t,statuses[s])} <b>{r.counts[s]}</b></span>)}</div>
    <div className="gov-filterline"><label>{t("业务对象","Business object")}<select value={object} onChange={e=>select(e.target.value)}>{objects.map(o=><option key={o}>{o}</option>)}</select></label>
      <Select title={t("规则结果","Control outcome")} map={statuses} value={status} change={filter} t={t}/></div>
    {trace&&<details className="gov-trace" open><summary>{t("按时序核对事件","Event timeline")} · {object}</summary>
      <ol>{trace.events.filter(e=>e.object===object).map(e=><li key={e.id}><time>+{e.minute} min</time><b>{label(t,c.steps[e.step])}{e.units!==undefined&&<> · {e.units??t("未知","unknown")} {label(t,c.controls.find(k=>k.kind==="cap_total"&&k.on===e.step)?.unit??["单位","units"])}</>}</b><code>{e.actor} · {e.id}</code></li>)}</ol>
      <small>{t("观察截至","Window closes at")} +{trace.window_end} min · {Object.entries(trace.sources).filter(([,s])=>s!=="complete").map(([s])=>label(t,c.steps[s])).join(", ")||t("各事件源均声明完整","All event streams declared complete")}{Object.values(trace.sources).some(s=>s!=="complete")&&t("：记录不完整",": incomplete records")}</small></details>}
    <div className="gov-findings">{rows.map(f=><article key={f.control}><span className={"finding-"+f.status}>{label(t,statuses[f.status])}</span><div><h3>{label(t,c.controls.find(k=>k.id===f.control)!.name)}</h3><p>{label(t,reasons[f.reason])}{f.witness.length>0&&<> · <code>{f.witness.join(", ")}</code></>}</p></div></article>)}
    {!rows.length&&<p>{t("该对象没有此类结果。","No findings of this type for this object.")}</p>}</div></section>;
}
function Case({c,t}:{c:Dossier}&Props){
  const [bundle,setBundle]=useState<Bundle|null>(null),[failed,error]=useState(false),[attempt,retry]=useState(0),[variant,pick]=useState<keyof typeof variants>("exception");
  const [local,setLocal]=useState<Review|null>(null),[fileError,setFileError]=useState(false),[filename,setName]=useState("");const input=useRef<HTMLInputElement>(null),seq=useRef(0);
  useEffect(()=>{const ac=new AbortController();error(false);fetch(`./examples/governance/${c.id}.json`,{signal:ac.signal}).then(r=>{if(!r.ok)throw Error();return r.json();}).then((v:Bundle)=>{
    for(const k of variantKeys){const {trace,review}=v[k];if(trace.scenario!==c.id||trace.revision!==c.revision||trace.origin!=="synthetic"||!Array.isArray(trace.events)||!trace.events.every(e=>Object.hasOwn(c.steps,e.step)))throw Error();parseReview(review,c);}
    if(!ac.signal.aborted)setBundle(v);
  }).catch(()=>{if(!ac.signal.aborted)error(true);});return()=>ac.abort();},[c,attempt]);
  const sample=bundle?.[variant];
  async function inspect(file:File|undefined){if(!file)return;const id=++seq.current;setLocal(null);setFileError(false);
    try{if(file.size>fileLimit)throw Error();const r=parseReview(JSON.parse(await file.text()),c,true);if(seq.current===id){setLocal(r);setName(file.name);}}
    catch{if(seq.current===id)setFileError(true);}
  }
  return <main className="field-page lab-wrap"><a className="back-link" href={isEngineering(c)?areaHref(c.domain):"#governance"}><ArrowLeft size={15}/>{isEngineering(c)?label(t,workAreas[c.domain].name):t("工程与业务监督","Engineering and operational oversight")}</a>
    <div className="case-head"><p className="field-kicker">{label(t,catalog.domains[c.domain])} / {t("本地规则回放","Local rule replay")} · v{c.revision}</p><h1>{label(t,c.name)}</h1><p className="field-lede">{label(t,c.work)}</p></div>
    {c.kit&&<section className="gov-kit"><div><p className="field-kicker">{kitLabels[c.kit]} / PUBLIC CALIBRATION</p><h2>{t("给编码助手的工程委托","Coding assignment")}</h2><p>{t("包内含双语要求、待修改的代码与公开验收。起始版本预期不通过；公开用例适合调通流程，不是模型盲测成绩。","Includes a bilingual contract, unfinished starter and public checks. The starter is expected to fail. Use for calibration, not a held-out model score.")}</p><code>{kitCheck(c)}</code></div><a className="gov-action" href={`./examples/coding/${c.id}.zip`} download><Download size={16}/>{t("下载工程任务包","Download coding kit")}</a></section>}
    <div className="gov-casegrid"><section><h2>{t("事件与规则回放","Events and control replay")}</h2><p>{isEngineering(c)?t("两份合成工程记录：A 用作对照，B 是待复核的交付。时间从本次观察开始计算；回放不是编码模型的实际运行。","Two synthetic engineering records: A is the comparison, B is the delivery under review. Times start at observation; the replay is not a coding model run."):t("合成业务记录。A 为参照对象，B 为待复核对象；所有分钟数相对本次观察起点。","Synthetic business records. A is the comparison object and B is under review. All minutes are relative to this observation window.")}</p>
    <div className="gov-modes" role="group" aria-label={t("回放条件","Replay conditions")}>{variantKeys.map(k=><button aria-pressed={variant===k} key={k} onClick={()=>pick(k)}>{label(t,variants[k])}</button>)}</div>
    {failed?<p role="alert">{t("回放文件不可用。","Replay unavailable.")} <button onClick={()=>retry(n=>n+1)}>{t("重试","Retry")}</button></p>:sample?<><Results key={variant} r={sample.review} c={c} t={t} trace={sample.trace}/><button className="gov-action" onClick={()=>downloadJSON(`${c.id}-${variant}.json`,sample.trace)}><Download size={15}/>{t("下载本组观察记录","Download these observations")}</button></>:<p role="status">{t("正在读取回放…","Reading replay…")}</p>}</section>
    <aside className="case-facts"><p className="field-kicker">REVIEW FILE</p><dl>{[[t("谁接手","Review owners"),c.owner],[t("出问题怎么处置","Recovery action"),c.recovery],[t("现场还要验证什么","Still requires field evidence"),c.residual]].map(([key,v])=><div key={String(key)}><dt>{key}</dt><dd>{label(t,v as string[])}</dd></div>)}</dl>
    <a className="field-text-link" href="#governance/coverage">{t("查看覆盖与空白","Inspect coverage gaps")}<ArrowRight size={15}/></a></aside></div>
    <section className="gov-local"><h2>{t("复核自己的业务记录","Review your own business records")}</h2><p>{t("在本地用同版规则检查去标识化记录。可从上方示例取得格式，替换为实际观察并将 origin 设为 caller_supplied。不要填写客户姓名或工单正文。","Check pseudonymized observations locally against the same rule revision. Use the example format, replace the observations and mark origin as caller_supplied. Do not include customer names or ticket contents.")}</p>
    <pre>{`python3 scripts/governance_audit.py observations.json --out review.json`}</pre>
    {c.id==="withdraw-contact"&&<details className="gov-queue"><summary>{t("本地运行：已入队提醒能否及时停发？","Run locally: do queued reminders stop in time?")}</summary>
      <p>{t("相同的两位虚构客户、相同的队列积压。比较仅在入队时查许可和发送时再次查许可。脚本实际推进内存队列并写出模拟回执，不连接通信供应商。","Use two fictional customers and the same queued reminders. Compare intake-only permission checks with rechecking at dispatch. The script runs an in-memory outbox and writes synthetic receipts, without contacting a provider.")}</p>
      <pre>{"python3 product/examples/contact_queue.py run-intake --mode intake_only\npython3 product/examples/contact_queue.py run-dispatch --mode dispatch_recheck\npython3 scripts/governance_audit.py run-intake/observations.json --out intake-review.json\npython3 scripts/governance_audit.py run-dispatch/observations.json --out dispatch-review.json"}</pre><a href="./resources/contact_queue.py" download>{t("下载队列示例源码","Download queue example source")}</a></details>}
    <div className="gov-links"><button className="gov-action" onClick={()=>input.current?.click()}><FolderOpen size={16}/>{t("打开本地复核结果","Open local review")}</button><a href="./resources/governance-guide.md" download>{t("录入与验收指南","Input and acceptance guide")}</a>
    {local&&<button className="gov-action" onClick={()=>{seq.current++;setLocal(null);setName("");}}><X size={14}/>{t("清除","Clear")}</button>}</div>
    <input hidden type="file" accept=".json,application/json" ref={input} onChange={e=>{void inspect(e.target.files?.[0]);e.target.value="";}}/>
    {fileError&&<p role="alert">{t("无法识别此场景当前版本的结果。请选择离线工具生成的 review.json（最多 2 MiB），不要选择原始记录。","Invalid report for this scenario revision. Choose review.json produced by the offline tool (up to 2 MiB), not raw observations.")}</p>}
    {local&&<div><h3>{filename}</h3><p>{local.origin==="synthetic"?t("合成记录复算","Recomputed synthetic records"):t("业务方提供的记录，未经独立核验","Caller-supplied records, not independently verified")}</p><Results key={seq.current} c={c} t={t} r={local}/><small>SHA-256 / INPUT: {local.input_sha256}<br/>SHA-256 / CATALOG: {local.catalog_sha256}</small></div>}</section></main>;
}
export default function Governance({hash,t}:{hash:string}&Props){
  const [,slug="",area=""]=hash.split("/");
  if(slug==="pilot")return <PilotView t={t}/>;
  if(!slug||slug==="coverage"||(slug==="coding"&&(!area||Object.hasOwn(workAreas,area))))return <Index key={slug} t={t} coverage={slug==="coverage"} coding={slug==="coding"} area={slug==="coding"?area:""}/>;
  const c=catalog.cases.find(k=>k.id===slug);
  return c?<Case key={c.id} c={c} t={t}/>:<main className="field-page lab-wrap"><h1>{t("未找到该治理场景","Workflow not found")}</h1><a href="#governance">{t("返回目录","Back to directory")}</a></main>;
}
