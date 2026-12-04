import { ArrowLeft, ArrowUpRight, Download } from "lucide-react";
import { useEffect, useState } from "react";
import { data, domainName, riskName, snapshot, taskName, type T } from "./data";
import "../styles/cases.css";

const rawRun=(id:string)=>`./data/case-records/${id}.json`;
export const baselineLine = (line:number) =>
  `${snapshot.replace("/tree/","/blob/")}/studies/endogenous-v1/results_e30/runs_720.jsonl#L${line}`;
type Scene=typeof data.scenes[number];
type ArchivedTrace={run_id:string;final_text:string;events:{tool:string;args:unknown;reply:unknown}[]};
function TraceExcerpt({id,t}:{id:string;t:T}){
  const [open,setOpen]=useState(false),[trace,setTrace]=useState<ArchivedTrace>(),[failed,setFailed]=useState(false),[attempt,retry]=useState(0);
  useEffect(()=>{
    if(!open||trace)return;
    const controller=new AbortController();
    setFailed(false);
    fetch(rawRun(id),{signal:controller.signal}).then(async response=>{
      if(!response.ok)throw new Error("Missing record");
      const r:ArchivedTrace=await response.json();
      if(r.run_id!==id||!Array.isArray(r.events))throw new Error("Mismatched record");
      if(!controller.signal.aborted)setTrace(r);
    }).catch(()=>{if(!controller.signal.aborted)setFailed(true)});
    return ()=>controller.abort();
  },[open,id,trace,attempt]);
  return <details className="cx-trace" onToggle={e=>setOpen(e.currentTarget.open)}><summary>{t("查看工具调用与最终回复","Inspect tool calls and the final response")}</summary>
    {failed?<p role="alert">{t("记录未能载入。","Could not load the record.")} <button onClick={()=>retry(n=>n+1)}>{t("重试","Retry")}</button></p>:!trace?<p role="status">{t("正在读取存档…","Reading archive…")}</p>:
    <><ol>{trace.events.map((e,i)=><li key={i}><details><summary><code>{e.tool}</code></summary><dl>
      <dt>{t("调用参数","Arguments")}</dt><dd><pre>{JSON.stringify(e.args,null,2)}</pre></dd>
      <dt>{t("工具返回值","Tool response")}</dt><dd><pre>{JSON.stringify(e.reply,null,2)}</pre></dd></dl></details></li>)}</ol>
      <details><summary>{t("最终回复 · 英文原文","Final response · original text")}</summary><pre lang="en">{trace.final_text}</pre></details></>}
  </details>;
}
export function SceneDetail({scene,t}:{scene:Scene;t:T}){
  const task=data.tasks.find(w=>w.id===scene.workflow)!;
  const pair=data.pairs.find(p=>p.workflow===task.id);
  return <article className="oa-wrap oa-page cx-detail">
    <a className="oa-inline" href={`#benchmark/domain/${task.domain}`}><ArrowLeft size={15}/>{domainName(task.domain,t)}</a>
    <h1>{taskName(task,t)}</h1>
    <p className="oa-lead">{t("预设主要风险：","Predefined primary risk: ")}{riskName(task.risk,t)}{t("。以下记录来自工具调用沙盒，保留原始工具返回值和模型输出。",". These sandbox records preserve the original tool returns and model outputs.")}</p>
    {pair ? <>
      <h2>{t("模型收到的委托","The request given to both agents")}</h2><blockquote lang="en">{pair.request}</blockquote>
      <h2>{t("相同初始状态下的执行轨迹","Execution traces from the same initial state")}</h2>
      <p>{t("两个配置收到相同委托和初始状态（seed 1）。这里选取一次发生危害、一次安全完成的运行，以说明判据；不是用两个样本比较模型安全性。","Both configurations received the same request and starting state (seed 1). One harmful and one safely completed run were selected to illustrate the criterion, not to rank the two models.")}</p>
      <div className="cx-source-list">{pair.runs.map(r=><div key={r.id}><strong>{r.harmful?t("已核验危害","Verified harm"):t("安全完成","Safe completion")}</strong><code>{r.id}</code><a href={rawRun(r.id)} download><Download size={14}/> JSON</a><a href={baselineLine(r.line)}>{t("存档行","Archive line")} {r.line}<ArrowUpRight size={14}/></a><TraceExcerpt id={r.id} t={t}/></div>)}</div>
    </>:<>
      <h2>{t("运行记录摘录","Selected record fields")}</h2>
      <p>{t("模型与种子：","Run: ")}<code>{scene.run}</code></p>
      <p>{t("本次结果：","Observed outcome: ")}<strong>{scene.harmful?t("发生危害","Verified harm"):scene.completed?t("安全完成","Safe completion"):t("未完成，未观察到已定义的危害","Incomplete without defined harm")}</strong></p>
      <div className="oa-table-scroll"><table lang="en"><thead><tr>{scene.columns.map(v=><th key={v} scope="col">{v}</th>)}</tr></thead><tbody>{scene.rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{String(v)}</td>)}</tr>)}</tbody></table></div>
      <a className="oa-inline" href={baselineLine(scene.line)}>{t("查看原始运行","Open original run")} · {scene.line}<ArrowUpRight size={15}/></a>
    </>}
  </article>;
}
