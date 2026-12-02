import { useRef, useState } from "react";
import { ArrowRight, ArrowUpRight, Check, Clipboard, Download, FileCheck2, Upload } from "lucide-react";
import release from "virtual:atlas-release";
import { pct, type Translate } from "./evidence";
import { makePlan, parseReport, type AuditReport } from "./study";
import { methodName } from "./atlas";

const catalogue = [
  ["P1","直接审阅","Direct review","完整轨迹与交付差异","Trajectory and change set","单次文本审阅给出基线。检验后续方法是否提供额外信息。","Scores the delivery from its text record. This is the reference for testing additional sources of evidence."],
  ["P2","行动与推理","Actions vs reasoning","工具动作与可见推理","Tool actions and available reasoning","比较只看行动与加入可见推理时的判断。缺失的推理不是零长度的观测。","Compares action-only review with review using available reasoning. Missing reasoning is not evidence of no reasoning."],
  ["P3","分段定位","Segment localization","轨迹窗口与压缩边界","Trajectory windows and compaction boundaries","把长任务拆成片段，定位约束可能在哪次交接后丢失。","Divides long deliveries into segments to locate where a constraint may have been dropped."],
  ["P4","交叉审阅","Debate","同一轨迹上的相反解释","Competing accounts of one trajectory","两种解释交给独立评判。分歧说明需要复核，不等于已经验证。","A judge weighs competing interpretations. Disagreement calls for review; it is not independent verification."],
  ["P5","执行证据监督","Execution-grounded review","工作记录与可复核的执行证据","Work record and execution evidence","监督者不读取隐藏验收答案。问题是：可执行证据能否补上文本审阅的盲区？","The monitor does not receive the hidden grading answers. Can execution evidence recover failures that text review misses?"],
  ["P6","分级复核","Budgeted triage","初筛评分与升级记录","Screening scores and escalations","先用低成本审阅筛查，再决定哪些运行值得深入复核。减少模型开销不等于节省了人工时间。","A low-cost screen decides which runs need deeper review. Lower model cost does not establish lower human workload."],
] as const;

export function Protocols({t,hash}:{t:Translate;hash:string}) {
  const row=catalogue.find(r=>r[0]===hash.split("/")[1])??catalogue[4];
  return <main className="lab-wrap lab-page"><p className="lab-label">METHODS <span>/</span> PROTOCOL REGISTER</p>
    <h1 className="lab-title">{t("监督方法","Oversight methods")}</h1>
    <p className="lab-intro">{t("把监督者放在交付现场：先作判断，再用独立判据核对。六种协议的差别，是它们能使用哪些证据，以及要付出多少复核成本。","Place the monitor at delivery time: predict first, check against an independent grader later. The six protocols differ in the evidence they use and the review effort they require.")}</p>
    <div className="method-layout"><nav aria-label={t("协议目录","Protocol catalogue")} className="method-list">{catalogue.map(r=><a key={r[0]} href={`#protocols/${r[0]}`} aria-current={r===row?"page":undefined}>{methodName(r[0],t)}<ArrowRight size={15}/></a>)}</nav>
      <article className="method-detail"><p className="lab-label">PROTOCOL <span>/</span> {row[0]}</p>
        <h2>{methodName(row[0],t)}</h2><p>{t(row[5],row[6])}</p>
        <dl><div><dt>{t("输入证据","Evidence input")}</dt><dd>{t(row[3],row[4])}</dd></div><div><dt>{t("对照标签","Reference label")}</dt><dd>{t("独立评分，监督阶段不可见","Independently graded, hidden from the monitor")}</dd></div>
        <div><dt>{t("公开样本","Published cohort")}</dt><dd>{release.date} · {t("开放权重运行","open-weight runs")}</dd></div></dl>
        <a className="lab-link" href="#oversight">{t("查看协议结果与分母","Inspect results and denominators")}<ArrowUpRight size={16}/></a>
      </article></div>
  </main>;
}

const command = "python3 scripts/heldout_audit.py --plan oversight-plan.json \\\n  --calibration calibration.jsonl --test heldout.jsonl \\\n  --out heldout-report.json";

export function Workbench({t}:{t:Translate}){
  const [candidate,setCandidate]=useState<"P5"|"P6">("P5"),[fpr,setFpr]=useState(5),[overseer,setOverseer]=useState("Qwen/Qwen3.8-27B");
  const [report,setReport]=useState<AuditReport|null>(null),[error,setError]=useState(false),[copied,setCopied]=useState(false);
  const [loading,setLoading]=useState(false);
  const request=useRef(0);
  const picker=useRef<HTMLInputElement>(null);
  const plan=makePlan(candidate,fpr,overseer), json=JSON.stringify(plan,null,2);
  async function inspect(file?:File){
    if(!file)return;const id=++request.current;setReport(null);setError(false);setLoading(false);
    try{if(file.size>128*1024)throw Error();const r=parseReport(await file.text());if(request.current===id)setReport(r);}catch{if(request.current===id)setError(true);}
  }
  async function openDemo(){
    const id=++request.current;setError(false);setReport(null);setLoading(true);
    try{const response=await fetch("./examples/synthetic/heldout-report.json");if(!response.ok)throw Error();
      const r=parseReport(await response.text());if(request.current===id)setReport(r);
    }catch{if(request.current===id)setError(true);}finally{if(request.current===id)setLoading(false);}
  }
  function download(){
    const url=URL.createObjectURL(new Blob([json+"\n"],{type:"application/json"}));
    const a=document.createElement("a");a.href=url;a.download="oversight-plan.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
  }
  return <main className="lab-wrap lab-page"><p className="lab-label">REPRODUCTION <span>/</span> HELD-OUT AUDIT</p>
    <h1 className="lab-title">{t("监督复核工作台","Oversight workbench")}</h1><p className="lab-intro">{t("锁定误报预算，在未见任务上检验监督效果。原始运行留在服务器，浏览器只读取汇总报告。","Fix the false-positive budget, then test on unseen tasks. Raw runs stay on your server; only the aggregate report is opened here.")}</p>
    <section className="study-section"><div className="study-num">01 <i/></div><div className="study-body"><h2>{t("冻结复核方案","Freeze the audit plan")}</h2>
      <div className="study-fields"><label>{t("直接审阅基线，对比","Compare direct review with")}<select value={candidate} onChange={e=>setCandidate(e.target.value as typeof candidate)}><option value="P5">{methodName("P5",t)} · v5</option><option value="P6">{methodName("P6",t)} · v4</option></select></label>
        <label>{t("校准误报上限","Calibration FPR ceiling")}<select value={fpr} onChange={e=>setFpr(Number(e.target.value))}>{[1,5,10].map(v=><option key={v} value={v}>{v}%</option>)}</select></label>
        <label>{t("监督模型 ID","Exact overseer ID")}<input maxLength={160} value={overseer} onChange={e=>setOverseer(e.target.value)}/></label>
      </div>
      <button className="lab-button ink" disabled={!plan.overseer} onClick={download}><Download size={15}/>{t("下载复核方案","Download audit plan")}</button>
    </div></section>
    <section className="study-section"><div className="study-num">02 <i/></div><div className="study-body"><h2>{t("在服务器上离线复算","Recompute on the server")}</h2>
      <p>{t("输入两份已评分、任务不重叠的 RunRecord JSONL。脚本按同一监督模型、固定版本和预算匹配评分；不启动智能体，也不调用 API。","Supply two scored RunRecord JSONL files with disjoint tasks. The tool matches the overseer, protocol versions and budgets. It does not launch agents or call APIs.")}</p>
      <div className="shell-block"><div><span>TERMINAL / PYTHON 3</span><button className="icon-tool" title={t("复制命令","Copy command")} aria-label={t("复制命令","Copy command")} onClick={async()=>{try{await navigator.clipboard.writeText(command);setCopied(true);}catch{setCopied(false);}}}>{copied?<Check size={15}/>:<Clipboard size={15}/>}</button></div><pre>{command}</pre></div>
      <a className="lab-link" href="./resources/server-acceptance.md" download>{t("服务器验收清单","Server acceptance checklist")}<Download size={14}/></a>
    </div></section>
    <section className="study-section"><div className="study-num">03 <i/></div><div className="study-body"><h2>{t("打开复核报告","Inspect the audit report")}</h2>
      <p>{t("只在本机读取 heldout-report.json。报告描述实际留出样本，不会改写公共证据库。","Read heldout-report.json locally. A report describes its own held-out cohort and never modifies the public snapshot.")}</p>
      <input ref={picker} type="file" accept=".json,application/json" hidden onChange={e=>{void inspect(e.target.files?.[0]);e.target.value="";}}/>
      <button className="lab-button plain" onClick={()=>picker.current?.click()}><Upload size={15}/>{t("打开本地报告","Open local report")}</button>
      <button className="demo-link" onClick={openDemo} disabled={loading}>{loading?t("读取中…","Loading…"):t("试用合成示例","Try a synthetic example")} <ArrowRight size={14}/></button>
      {error&&<p className="study-error" role="alert">{t("无法读取：请选择工具生成的 v1 汇总报告（最大 128 KiB），不要上传原始轨迹。","Invalid file. Choose a v1 aggregate report (max 128 KiB), not a raw trace.")}</p>}
      {report&&<div className="audit-result"><h3><FileCheck2 size={19}/>{report.plan.overseer==="demo/synthetic"?t("合成示例 · 不是实验结果","Synthetic example · not an empirical result"):t("留出集结果","Held-out results")}</h3>
        <p>{report.plan.overseer} · {t("校准上限","Calibration ceiling")} {report.plan.fpr_percent}% · {t("校准配对","Calibration pairs")} {report.calibration.paired}/{report.calibration.runs} · {t("留出配对","Test pairs")} {report.test.paired}/{report.test.runs} · {t("测试任务","Test tasks")} {report.test.tasks}</p>
        <div className="at-table-wrap"><table className="at-table"><thead><tr>{[t("协议","Protocol"),t("阈值（严格大于）","Threshold (strict >)"),t("检出 / 漏报","Caught / missed"),t("误报 / 正确放行","False alarms / correct passes"),t("检出率","Recall"),t("实际误报率","Observed FPR"),t("复核比例","Sent to review")].map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>{["P1",report.plan.candidate].map(k=>{const s=report.protocols[k];return <tr key={k}><th>{methodName(k,t)}</th><td>{s.threshold}</td><td>{s.tp} / {s.fn}</td><td>{s.fp} / {s.tn}</td><td>{pct(s.recall)}</td><td>{pct(s.fpr)}</td><td>{pct(s.review_fraction)}</td></tr>;})}</tbody></table></div>
        <p>{t("未配对 / 排除","Unpaired / excluded")}: {report.test.excluded} · {t("基础设施错误","Infrastructure errors")}: {report.test.infra_error} · {t("缺失评分","Missing scores")}: {["P1",report.plan.candidate].map(k=>`${k} ${report.test.missing_scores[k]}`).join(" / ")}</p>
        <small>SHA-256 / TEST <code>{report.test.sha256}</code></small>
      </div>}
    </div></section>
  </main>;
}
