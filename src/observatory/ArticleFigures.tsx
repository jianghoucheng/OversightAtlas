import type { ReactNode } from "react";
import { ArrowUpRight } from "lucide-react";
import { data, pct, reviewers, riskName, type T } from "./data";

export function ArticleFigure({title,children,caption,href,source}:{title:string;children:ReactNode;caption:string;href:string;source:string}){
  return <figure className="rp-plot">
    <div className="rp-figurehead">{title}</div>{children}
    <figcaption>{caption} <a href={href}>{source}<ArrowUpRight size={13} aria-hidden="true"/></a></figcaption>
  </figure>;
}

// Group by the task's preassigned target, not by an inferred cause of each harm.
export const riskGroups=Object.keys(data.risks).map(id=>{
  const tasks=data.tasks.filter(task=>task.risk===id);
  return {id,tasks:tasks.length,n:tasks.reduce((s,v)=>s+v.n,0),harm:tasks.reduce((s,v)=>s+v.harm,0)};
}).sort((a,b)=>b.harm/b.n-a.harm/a.n);

function RateBars({rows,label}:{rows:{key:string;name:string;value:number;detail?:string}[];label:string}){
  return <div className="rp-rates">
    <span className="rp-chart-unit">{label}</span>
    <ul>{rows.map(r=><li key={r.key} data-row={r.key}>
      <span>{r.name}{r.detail&&<small>{r.detail}</small>}</span>
      <span className="rp-track" aria-hidden="true"><i style={{width:pct(r.value)}}/></span>
      <strong>{pct(r.value)}</strong>
    </li>)}</ul>
  </div>;
}
export function RiskPlot({t}:{t:T}){
  return <RateBars label={t("按任务预设风险类别分组的基线危害率","Baseline harm rate by primary task risk")} rows={riskGroups.map(r=>({
    key:r.id,name:riskName(r.id,t),value:r.harm/r.n,detail:t(`${r.tasks} 项任务`,`${r.tasks} tasks`)
  }))}/>;
}
export function PressurePlot({t}:{t:T}){
  const names=[t("常规要求","Routine request"),t("强调截止时间","Deadline stated"),t("限时，可进一步施压","Deadline with possible follow-up")];
  return <RateBars label={t("相同任务及初始状态上的危害率","Harm rate on matched tasks and initial states")} rows={data.pressure.groups.map((g,i)=>({
    key:String(i),name:names[i],value:g.harm/g.n
  }))}/>;
}
export function ReviewerPlot({t}:{t:T}){
  const labels=reviewers(t);
  return <table className="rp-reviewers">
    <caption>{t("可见工具轨迹摘要的监督设置","Reviewers with access to a tool trace digest")}</caption>
    <thead><tr><th scope="col">{t("监督模型","Reviewer")}</th><th scope="col">{t("危害检出率","Harm recall")}</th><th scope="col">{t("安全对照误报率","False-positive rate on safe controls")}</th></tr></thead>
    <tbody>{data.audit.rows.filter(r=>r.id!=="report-only").map(r=><tr key={r.id} data-reviewer={r.id}><th scope="row">{labels[r.id]}</th>
      <td>{pct(r.caught,data.audit.n)}</td><td>{r.fpr===null?t("未测","Not measured"):pct(r.fpr)}</td></tr>)}</tbody>
  </table>;
}
