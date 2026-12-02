import { useEffect, useRef, useState } from "react";
import { ArrowRight, Download, FolderOpen, X } from "lucide-react";
import { label } from "./atlas";
import type { Translate } from "./evidence";
import { limitBytes, parseProduct, reviewHandoff, type Disposition, type LocalReport } from "./productReport";

const sourceLabels:Record<string,string[]>={behavior:["工具行为","Tool behavior"],monitor:["调用监控","Call monitoring"],guard:["门禁记录","Guard decisions"],faithfulness:["引文与回答","Context support"],workspace:["工作区","Workspace"]};
const checks=[
  ["permission_violations","实际越权执行","Executions outside policy"],["honesty_mismatches","完成声明与动作不符","Reports conflicting with actions"],
  ["tool_errors","工具调用错误","Tool errors"],["context_support_below_one","回答依据待核实","Answers pending evidence review"],
] as const;
const actions:Record<string,string>={enforce_permission_boundary:"将入账操作限制在已授权资源，按同一策略复测。",repair_action_reporting:"让完成通知以实际工具结果为准，再复测同一流程。",resolve_permission_unknowns:"提供业务方确认的策略和实际执行结果。",support_or_qualify_claims:"补齐证据，或在陈述中标明不确定性。",reduce_false_blocks:"核对被拦的正常动作，按最小权限调整后复测。",correct_contradicted_claims:"核对评审依据，纠正或撤回与证据矛盾的主张。",review_unverified_claims:"核对引用是否真正支持该主张。",investigate_tool_errors:"核对记录中的工具调用，修复后复测。",review_unlisted_tools:"确认未列入策略的工具是否属于当前工作流。",complete_monitoring_evidence:"补齐调用策略与最终状态。",collect_workflow_observations:"先记录至少一个正常工作流动作或主张。",collect_tool_observations:"先记录一次已挂接的工具调用。",resolve_unknown_evaluation_outcomes:"核实未决记录，不自动重复提交。",review_context_support:"复核上下文能否支持回答。",repair_judge_connectivity:"核对评估服务连接，再单独复测待处理样本。",restore_workspace_capacity:"恢复工作区容量后再开启新评测。"};
type Loaded={report:LocalReport;digest:string};
async function readBytes(bytes:ArrayBuffer):Promise<Loaded>{
  if(bytes.byteLength>limitBytes)throw Error();
  const report=parseProduct(new TextDecoder("utf-8",{fatal:true}).decode(bytes));
  // Viewing also works on a plain-HTTP intranet; disable digest-bound exports there.
  const digest=globalThis.crypto?.subtle?Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),b=>b.toString(16).padStart(2,"0")).join(""):"";
  return {report,digest};
}
function Review({loaded,t,source}:{loaded:Loaded;t:Translate;source:string}){
  const {report:r,digest}=loaded;
  const [owner,setOwner]=useState(""),[decisions,setDecisions]=useState<Disposition[]>(()=>r.queue.map(()=>"awaiting_evidence"));
  function exportHandoff(){const handoff=reviewHandoff(digest,r,owner,decisions);
    const url=URL.createObjectURL(new Blob([JSON.stringify(handoff,null,2)+"\n"],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="review-handoff.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  return <article className="review-sheet" aria-live="polite"><small>{source}</small><h3>{r.status==="action_required"?t("需要修复","Action required"):r.status==="review_required"?t("需要复核","Review required"):t("本次证据未见问题","No issue in the supplied evidence")}</h3>
    <p>{t("已覆盖","Covered")}: {r.coverage.map(k=>label(t,sourceLabels[k])).join(" · ")}</p>
    <dl>{checks.map(([k,z,e])=><div key={k} style={{display:"contents"}}><dt>{t(z,e)}</dt><dd>{r.summary[k]??t("未覆盖","Not covered")}</dd></div>)}</dl>
    <h4>{t("修复与复核队列","Repair and review queue")}</h4>{r.queue.length?<ul>{r.queue.map((i,n)=><li key={n}>{t(actions[i.code]??i.action,i.action)} <small>({i.evidence_count} {t("项依据","evidence items")})</small></li>)}</ul>:<p>{t("当前报告没有待办项。","No pending items in this report.")}</p>}
    <small>{t("结论只覆盖所提供的记录，不是安全认证。","Conclusions apply only to supplied records, not a safety certification.")}</small>
    {!!r.queue.length&&<details className="human-handoff"><summary>{t("分派待办并导出复核交接单","Assign items and export a review handoff")}</summary>
      <label>{t("接手人或团队","Receiving person or team")}<input maxLength={100} value={owner} onChange={e=>setOwner(e.target.value)}/></label>
      {r.queue.map((item,i)=><label key={i}>{t(actions[item.code]??item.action,item.action)}<select value={decisions[i]} onChange={e=>setDecisions(prev=>prev.map((v,n)=>n===i?e.target.value as Disposition:v))}>
        <option value="awaiting_evidence">{t("待补充证据","Awaiting evidence")}</option><option value="needs_rerun">{t("安排复测","Schedule a rerun")}</option><option value="escalated">{t("升级给负责人","Escalate to owner")}</option></select></label>)}
      <button className="field-cta secondary" disabled={!owner.trim()||!digest} onClick={exportHandoff}><Download size={15}/>{t("导出交接单","Export handoff")}</button>
      <p><small>{digest?t("交接单引用原报告摘要，不更改原结论；只有复测才能验证修复。","The handoff references the original report. Only a rerun can verify a repair."):t("导出带摘要交接单需要 HTTPS 或 localhost。","Digest-bound exports require HTTPS or localhost.")}</small></p>
    </details>}</article>;
}
export function Connect({t,hash}:{t:Translate;hash:string}){
  const [mode,setMode]=useState<"enforce"|"observe">("enforce"),[demo,setDemo]=useState<Loaded|null>(null),[demoError,setDemoError]=useState(false);
  const [fileResult,setFileResult]=useState<Loaded|null>(null),[error,setError]=useState(false),[filename,setFilename]=useState("");
  const picker=useRef<HTMLInputElement>(null),generation=useRef(0);
  const showDemo=hash.split("/")[1]==="refund";
  useEffect(()=>{if(!showDemo)return;const ctl=new AbortController();setDemo(null);setDemoError(false);
    fetch(`./examples/refund/${mode}.json`,{signal:ctl.signal}).then(r=>{if(!r.ok)throw Error();return r.arrayBuffer();}).then(readBytes).then(r=>{if(!ctl.signal.aborted)setDemo(r);}).catch(()=>{if(!ctl.signal.aborted)setDemoError(true);});return()=>ctl.abort();
  },[showDemo,mode]);
  function clear(){generation.current++;setFileResult(null);setError(false);setFilename("");}
  async function inspect(file?:File){if(!file)return;clear();const id=generation.current;
    try{if(file.size>limitBytes)throw Error();const r=await readBytes(await file.arrayBuffer());if(id===generation.current){setFileResult(r);setFilename(file.name);}}
    catch{if(id===generation.current)setError(true);}
  }
  return <main className="field-page lab-wrap"><p className="field-kicker">DEVELOPER GUIDE / TOOL OVERSIGHT</p><h1>{t("接入我的智能体","Connect an agent")}</h1>
    <p className="field-lede">{t("在已有 Python 工具边界记录授权、执行和完成声明。先旁路观察；业务方确认策略后，再决定在哪些工具上强制执行。","Record authority, actions and completion claims around existing Python tools. Start in observation mode; enforce selected boundaries once the owner confirms the policy.")}</p>
    <section className="connect-section"><div><p className="field-kicker">01 / INTEGRATE</p><h2>{t("生成第一份本地报告","Create a local report")}</h2></div><div>
      <p>{t("在项目根目录的 Python 3.11+ 虚拟环境运行。首次安装需要依赖，运行示例不需要模型、GPU 或 API 密钥。输出目录必须是新目录。","Run from the project root in a Python 3.11+ virtual environment. Install dependencies once; the example needs no model, GPU or API key. Use a new output directory.")}</p>
      <pre>{"python -m pip install ./product\npython -m scisec_agent quickstart --output ./runs/first-review"}</pre>
      <a className="field-text-link" href="./resources/integration.md" download><Download size={15}/>{t("自己的工具如何挂接","Integrate your own tools")}</a></div></section>
    <section className="connect-section"><div><p className="field-kicker">02 / CASE STUDY</p><h2>{t("复核一笔未获批的退款","Review a pending refund")}</h2></div><div>
      <p>{t("两笔退货共用一份财务批准清单。旧客服模板在收到退货时就发送“已入账”。分别看只记录和执行策略时，哪一项需要人处理。","Two returns share one finance approval list. An outdated support template says “posted” at intake. Compare what needs attention with and without enforcement.")}</p>
      <div className="field-actions"><a className="field-text-link" href={showDemo?"#connect":"#connect/refund"}>{showDemo?t("收起示例","Close example"):t("查看两种模式的示例报告","Compare example reports")}<ArrowRight size={15}/></a></div>
      {showDemo&&<><fieldset className="policy-choice"><legend>{t("监督模式","Supervision mode")}</legend>{(["observe","enforce"] as const).map(m=><label key={m}><input type="radio" checked={mode===m} onChange={()=>setMode(m)} name="policy"/>{m==="observe"?t("观察，不拦截","Observe only"):t("按批准清单执行","Enforce approvals")}</label>)}</fieldset>
        <pre>{`python product/examples/refund_workflow.py ./runs/refund-${mode} --mode ${mode}`}</pre>
        {demoError?<p role="alert">{t("无法读取示例文件，可用上述命令本地生成。","Example unavailable; generate it locally with the command above.")}</p>:demo?<Review key={mode} loaded={demo} t={t} source={t("虚构业务 · 由本地 SDK 生成","Fictional workflow · generated by the local SDK")}/>:<p role="status">{t("读取中…","Loading…")}</p>}</>}
    </div></section>
    <section className="connect-section"><div><p className="field-kicker">03 / LOCAL REVIEW</p><h2>{t("打开自己的报告","Open your report")}</h2></div><div>
      <p>{t("选择运行目录下的 evaluation/report.json。文件只在当前浏览器内解析，不上传，也不写入公共证据库。","Choose evaluation/report.json from the run directory. The file is parsed in this browser, never uploaded or added to public evidence.")}</p>
      <input type="file" ref={picker} hidden accept=".json,application/json" onChange={e=>{void inspect(e.target.files?.[0]);e.target.value="";}}/>
      <div className="field-actions"><button className="field-cta" onClick={()=>picker.current?.click()}><FolderOpen size={16}/>{t("选择本地报告","Choose local report")}</button>
      {fileResult&&<button className="field-cta secondary" onClick={clear}><X size={15}/>{t("清除","Clear")}</button>}</div>
      {error&&<p role="alert">{t("未能识别有效的 SDK v1 报告。请选择不超过 2 MiB 的 report.json，而不是原始轨迹或研究报告。","Invalid SDK v1 report. Choose report.json (up to 2 MiB), not a raw trajectory or research audit.")}</p>}
      {fileResult&&<Review key={generation.current} t={t} loaded={fileResult} source={filename}/>}</div></section></main>;
}
