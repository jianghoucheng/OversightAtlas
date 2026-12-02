import { useRef,useState } from "react";
import { ArrowLeft,Download,FolderOpen } from "lucide-react";
import type { Translate } from "../evidence";
import { parsePilot,pilotLimit,pilotMetrics,type Pilot } from "./pilot";
export function PilotView({t}:{t:Translate}){
  const [p,set]=useState<Pilot|null>(null),[name,setName]=useState(""),[channel,select]=useState(""),[error,setError]=useState(false),[busy,setBusy]=useState(false);
  const generation=useRef(0),input=useRef<HTMLInputElement>(null);
  async function open(file?:File){
    const n=++generation.current;set(null);setError(false);setBusy(true);select("");
    try{let text:string;if(file){if(file.size>pilotLimit)throw Error();text=await file.text();}
      else{const r=await fetch("./examples/governance-pilot.json");if(!r.ok)throw Error();text=await r.text();}
      const v=parsePilot(text);if(n===generation.current){set(v);setName(file?.name??"governance-pilot.json");}}
    catch{if(n===generation.current)setError(true);}finally{if(n===generation.current)setBusy(false);}
  }
  const rows=p?["baseline","candidate"].map(k=>pilotMetrics(p,channel,k as "baseline"|"candidate")):[];
  const fraction=(a:number,b:number)=>b?`${a} / ${b}`:`0 / 0 (${t("无分母","no denominator")})`;
  const titles=[t("送审 / 去向已知","Sent for review / known routing"),t("漏送审 / 应送审","Missed / review required"),t("多送审 / 可常规处理","Unnecessary referrals / routine"),t("可比判断 / 全部配对","Comparable routing / all pairs"),t("已验收 / 全部配对","Accepted / all pairs"),t("交付尚未核验","Unverified deliveries"),t("有计时 / 全部配对","Timed / all pairs"),t("全部人工分钟","Total person-minutes"),t("每次有效交付的人工分钟","Person-minutes per accepted delivery")];
  const values=rows.map(r=>[fraction(r.reviewed,r.knownRoute),fraction(r.missed,r.needs),fraction(r.unnecessary,r.routine),fraction(r.paired,r.total),
    fraction(r.accepted,r.total),r.unverified,fraction(r.timed,r.total),r.minutes??t("不可估计","Not estimable"),r.perDelivery?.toFixed(1)??t("不可估计","Not estimable")]);
  return <main className="field-page lab-wrap"><a className="back-link" href="#governance"><ArrowLeft size={15}/>{t("业务治理与监督","Operational oversight")}</a>
    <div className="case-head"><p className="field-kicker">FIELD STUDY / PAIRED PILOT</p><h1>{t("现场试点对照","Field pilot comparison")}</h1><p className="field-lede">{t("在同一批业务事项上比较两种监督策略：少看了多少，不该放行的漏了多少，完成一次有效交付用了多少人工时间。","Compare two oversight policies on the same work: how much review was avoided, which necessary referrals were missed, and how much human time each accepted delivery required.")}</p></div>
    <div className="gov-links"><button className="gov-action" onClick={()=>input.current?.click()}><FolderOpen size={16}/>{t("打开本地试点记录","Open local pilot records")}</button><button className="gov-action" onClick={()=>void open()}>{t("查看合成对照","View synthetic comparison")}</button><a href="./examples/governance-pilot.json" download><Download size={14}/>{t("下载输入样例","Download input example")}</a></div>
    <input type="file" accept=".json,application/json" ref={input} hidden onChange={e=>{const f=e.target.files?.[0];if(f)void open(f);e.target.value="";}}/>
    {busy&&<p role="status">{t("正在读取…","Loading…")}</p>}{error&&<p role="alert">{t("文件无效。请提供 v1 配对记录（不超过 2 MiB），重复业务号和缺少一组策略的行会被拒绝。","Invalid input. Use v1 paired records (up to 2 MiB), without duplicate case IDs or missing policy arms.")}</p>}
    {p&&<section className="gov-pilot-result"><h2>{p.origin==="synthetic"?t("合成对照 · 不是实测效果","Synthetic comparison · not empirical performance"):t("业务方提供的试点记录","Caller-supplied pilot records")}</h2><p>{name}</p>
      <div className="gov-filterline"><label>{t("服务渠道","Service channel")}<select value={channel} onChange={e=>select(e.target.value)}><option value="">{t("全部","All")}</option><option value="standard">{t("标准渠道","Standard")}</option><option value="assisted">{t("辅助渠道","Assisted")}</option><option value="other">{t("其他","Other")}</option></select></label><button className="gov-action" onClick={()=>{set(null);setName("");}}>{t("清除本地数据","Clear local data")}</button></div>
      <table className="gov-pilot-table"><thead><tr><th>{t("观察项","Measure")}</th><th>{t("基线策略","Baseline")}</th><th>{t("候选策略","Candidate")}</th></tr></thead><tbody>{titles.map((s,i)=><tr key={i}><th>{s}</th><td>{values[0][i]}</td><td>{values[1][i]}</td></tr>)}</tbody></table></section>}
    <section className="gov-local"><h2>{t("这些数字如何解释","How to interpret the numbers")}</h2><p>{t("应否送审由独立业务复核人标注。比较漏送审和多送审时，两组使用相同的已标注、去向已知样本。人工时间包括处置、误拦和返工；未计时不等于零。分渠道比较不是公平认证，也不能说明策略改变导致了差异。记录仅在浏览器内处理。","An independent reviewer supplies the reference routing label. Missed and unnecessary referrals use identical labelled pairs with known routing in both arms. Human time includes handling, false holds and rework. Missing time is not zero. Channel comparisons are not a fairness certification or causal attribution. Records are processed in this browser.")}</p><a className="field-text-link" href="./resources/governance-guide.md" download>{t("试点采集口径与验收要求","Pilot collection and acceptance guide")}<Download size={14}/></a></section></main>;
}
