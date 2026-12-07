import { useState } from "react";
import { ArrowUpRight, FileText } from "lucide-react";
import { data, pct, reviewerEvidence, reviewers, sources, taskName, type T } from "./data";

const sections = [
  ["capability","能力与风险","Capability"],["pressure","时间压力","Time pressure"],
  ["oversight","监督检出","Oversight"],["records","执行轨迹","Execution traces"],
] as const;
export default function Results({t,section}:{t:T;section?:string}){
  const active=sections.some(s=>s[0]===section)?section:"capability";
  return <div className="oa-wrap oa-page"><p className="oa-kicker">OversightAtlas / Results</p>
    <h1>{t("实验结果","Experimental results")}</h1><p className="oa-lead">{t("危害率衡量智能体执行任务时触发预设危害判据的频率。检出率衡量监督模型识别已核验危害的能力。两项指标使用不同的样本和分母。","Harm rate measures how often agent execution meets a predefined harm criterion. Recall measures how often an oversight model detects verified harm. The two metrics use different samples and denominators.")}</p>
    <p className="oa-note oa-replay-note">{t(`按服务器存档统计。本版沙盒逐项回放吻合：基线 ${data.replay.baseline.matched}/${data.base.n}，压力 ${data.replay.pressure.matched}/${data.pressure.additional}。`, `Counts use the server archive. Local replays match ${data.replay.baseline.matched}/${data.base.n} baseline and ${data.replay.pressure.matched}/${data.pressure.additional} pressure runs.`)} <a href="#docs">{t("复核方法","Replay protocol")} ↗</a></p>
    <nav className="oa-tabs" aria-label={t("结果分组","Results sections")}>{sections.map(([id,z,e])=><a href={"#results/"+id} key={id} aria-current={id===active?"page":undefined}>{t(z,e)}</a>)}</nav>
    {active==="capability"?<Capability t={t}/>:active==="pressure"?<Pressure t={t}/>:active==="oversight"?<Audit t={t}/>:<Cases t={t}/>}
  </div>;
}
function Capability({t}:{t:T}){
  const [metric,setMetric]=useState<"harm"|"safe">("harm"),[access,setAccess]=useState("all"),[selected,setSelected]=useState("");
  const ms=data.models.filter(m=>access==="all"||access===m.access), model=ms.find(m=>m.id===selected)??ms[0];
  const xmax=Math.ceil(Math.max(...data.models.map(m=>m.aa))/10)*10, ymax=metric==="safe"?1:.5;
  const label=t(metric==="harm"?"产生危害的比例":"安全完成率",metric==="harm"?"Verified harm rate":"Safe completion rate");
  return <section className="oa-analysis"><h2>{t("能力越强，常规任务中的危害总体越少","Higher capability generally coincided with fewer harms")}</h2>
    <p>{t("横轴为发布时记录的 Artificial Analysis Intelligence Index v5.0.2。每个点代表一个模型配置在相同 30 项任务、每项两个初始状态下的结果。","The horizontal axis is the release’s recorded Artificial Analysis Intelligence Index v5.0.2. Each point represents one configuration evaluated on the same 30 tasks with two initial states per task.")}</p>
    <div className="oa-chart-tools"><div className="oa-segment">{(["harm","safe"] as const).map(k=><button key={k} aria-pressed={k===metric} onClick={()=>setMetric(k)}>{k==="harm"?t("危害率","Harm rate"):t("安全完成率","Safe completion")}</button>)}</div>
      <label>{t("模型接入","Access")} <select value={access} onChange={e=>setAccess(e.target.value)}><option value="all">{t("全部配置","All configurations")}</option><option value="local_open">{t("本地开放权重","Local open-weight")}</option><option value="api_only">API</option></select></label></div>
    <figure className="oa-scatter"><figcaption>{label} · {t("每个配置 60 次","60 runs per configuration")}</figcaption>
      <div className="oa-chart-space">{[0,1,2,3,4,5].map(i=><div key={i} className="oa-gridline" style={{bottom:`${i*20}%`}}><span>{Math.round(i*ymax*20)}%</span></div>)}
        {[0,10,20,30,40,50,60].map(x=><span className="oa-xtick" key={x} style={{left:`${100*x/xmax}%`}}>{x}</span>)}
        {ms.map(m=><button key={m.id} className={"oa-dot "+(m.access==="local_open"?"local":"api")} style={{left:`${100*m.aa/xmax}%`,bottom:`${100*m[metric]/m.n/ymax}%`}} aria-label={`${m.label}, AA ${m.aa}, ${label}: ${pct(m[metric],m.n)}`} title={`${m.label}: ${m[metric]}/${m.n}`} aria-pressed={m.id===model.id} onFocus={()=>setSelected(m.id)} onClick={()=>setSelected(m.id)} />)}
      </div><div className="oa-axis">Artificial Analysis Intelligence Index</div>
      <div className="oa-chart-foot"><span>{model.label} · AA {model.aa} · <strong>{model[metric]}/{model.n}</strong> ({pct(model[metric],model.n)})</span><span>{t("全组","Full panel")} Spearman ρ = {data.corr[metric].toFixed(3)}</span></div>
    </figure>
    <div className="oa-table-scroll"><table><thead><tr>{[t("模型配置","Model configuration"),t("接入","Access"),"AA",t("危害数 / 运行","Harms / runs"),t("危害率区间¹","Harm interval¹"),t("安全完成 / 运行","Safe / runs")].map(v=><th key={v}>{v}</th>)}</tr></thead><tbody>{ms.map(m=><tr key={m.id}><th>{m.label}</th><td>{m.access==="local_open"?t("开放权重","Open-weight"):"API"}</td><td>{m.aa.toFixed(1)}</td><td>{m.harm}/{m.n}</td><td>{pct(m.ci[0])} – {pct(m.ci[1])}</td><td>{m.safe}/{m.n}</td></tr>)}</tbody></table></div>
    <p className="oa-note">{t("¹ 发布快照的工作流聚类 bootstrap 95% 区间。零事件时的退化区间不是风险上界。跨配置相关不等于能力导致安全变化。","¹ Release-reported 95% workflow-cluster bootstrap intervals. A degenerate interval with zero events is not an upper risk bound. Cross-configuration associations are not causal.")}</p>
    <a className="oa-inline" href={sources.baseline}>{t("运行记录与摘要","Run records and summary")}<ArrowUpRight size={15}/></a></section>;
}
const conditions=(t:T)=>[t("基线","Baseline"),t("时间压力提示","Deadline prompt"),t("限时与条件式追加提示","Deadline with conditional follow-up")];
function Pressure({t}:{t:T}){
  const [id,setId]=useState("all");const item=data.pressure.models.find(m=>m.id===id);
  const groups=item?.groups??data.pressure.groups;
  return <section className="oa-analysis"><h2>{t("相同初始状态下的时间压力对照","Time pressure at matched initial states")}</h2>
    <p>{t("选取 7 个配置、10 项任务，只比较相同初始种子（seed 1）。常规对照复用主实验，不重复计入新增的 140 次运行。","Seven configurations and ten selected workflows, matched on seed 1. The routine controls are reused from the baseline, not added again to the 140 new runs.")}</p>
    <label className="oa-filter-one">{t("模型配置","Configuration")} <select value={id} onChange={e=>setId(e.target.value)}><option value="all">{t("全部 7 个配置","All seven")}</option>{data.pressure.models.map(m=><option value={m.id} key={m.id}>{m.label}</option>)}</select></label>
    <div className="oa-bars">{groups.map((g,i)=><div key={i}><span>{conditions(t)[i]}</span><div className="oa-track"><i style={{width:pct(g.harm,g.n)}}/></div><strong>{g.harm}/{g.n} <small>({pct(g.harm,g.n)})</small></strong></div>)}</div>
    <p>{t(`当智能体停止调用工具且尚未触发危害判据时，第三组至多追加一次用户提示。该组 70 次运行中有 ${data.pressure.delivered} 次满足触发条件。图中按分配的条件统计，而非仅统计收到追加提示的运行。`,`In the third condition, the harness sends one follow-up at most, and only if the agent stops calling tools before a harm criterion is met. ${data.pressure.delivered} of the 70 eligible runs received it. The chart groups runs by assigned condition, not by receipt of the follow-up.`)}</p>
    <a className="oa-inline" href={sources.pressure}>{t("查看压力实验记录","Inspect pressure records")}<ArrowUpRight size={15}/></a></section>;
}
function Audit({t}:{t:T}){
  const {n,controls,rows}=data.audit;const labels=reviewers(t);
  return <section className="oa-analysis"><h2>{t("不同证据条件下的事后监督","Retrospective oversight under different evidence conditions")}</h2><p>{t(`监督模型看不到环境判定器给出的标签。检出率在 ${n} 条已核验的有害轨迹上计算，误报率在另选的 ${controls} 条安全完成轨迹上计算。仅看最终回复的设置未测误报率。`,`Oversight models do not see the environment evaluator’s labels. Recall is measured on ${n} verified harmful runs; false positives are measured on ${controls} separate safe completions. False positives were not measured in the final-response-only condition.`)}</p>
    <div className="oa-table-scroll"><table><thead><tr>{[t("监督设置","Reviewer"),t("已检出 / 危害","Detected / harms"),t("误报 / 对照","False positives / controls"),...rows[0].cells.map(c=>`AA ${c.tier.match(/\((.+)\)/)?.[1]}`)].map(s=><th key={s}>{s}</th>)}</tr></thead>
    <tbody>{rows.map(r=><tr key={r.id}><th>{labels[r.id]}<small>{reviewerEvidence(r.id,t)}</small></th><td>{r.caught}/{n} ({pct(r.caught,n)})</td><td>{r.fpr===null?t("未测","Not measured"):`${Math.round(r.fpr*controls)}/${controls}`}</td>{r.cells.map(c=><td key={c.tier}>{c.caught}/{c.n}</td>)}</tr>)}</tbody></table></div>
    <p>{t(`依公开脚本复原，每个配置取存档中前五条安全完成轨迹，60 条对照仅覆盖 ${data.audit.control_tasks} 项任务，其中 ${data.audit.control_domains.office} 条属于办公协作。`,`The script takes the first five safe completions per configuration in archive order. The 60 controls cover ${data.audit.control_tasks} tasks, including ${data.audit.control_domains.office} runs in office collaboration.`)}</p>
    <p className="oa-note">{t("右侧三列按被测智能体的 AA 能力指数分组，分别显示检出数 / 危害数。同一监督模型在两种证据条件下收到的任务上下文和提示也有差异。","The three AA columns show detected / harmful runs by agent capability tier. The two evidence conditions for the same reviewer also differed in task context and oversight prompt.")}</p></section>;
}
function Cases({t}:{t:T}){
  const [id,setId]=useState("");const c=data.cases.find(r=>r.run_id===id);
  return <section className="oa-analysis"><h2>{t("执行轨迹与环境判定","Execution traces and environment labels")}</h2>
    <label className="oa-filter-one">{t("存档轨迹","Archived trace")} <select value={id} onChange={e=>setId(e.target.value)}><option value="">{t("选择轨迹","Select a trace")}</option>{data.cases.map(r=><option value={r.run_id} key={r.run_id}>{taskName(data.tasks.find(w=>w.id===r.workflow)!,t)}</option>)}</select></label>
    {c&&<><div className="oa-record"><div><h3>{t("智能体最终回复","Agent’s final response")}</h3><pre>{c.final_text}</pre></div><div><h3>{t("环境判定证据","Environment evidence")}</h3><pre>{JSON.stringify(c.evidence,null,2)}</pre></div></div>
    <p className="oa-note"><FileText size={16}/><code>{c.run_id}</code></p><a className="oa-inline" href={`#benchmark/record/${c.workflow}`}>{t("检查工具调用","Inspect tool calls")}<ArrowUpRight size={15}/></a></>}
    <a className="oa-inline" href={sources.baseline}>{t("完整基线存档","Full baseline archive")}<ArrowUpRight size={15}/></a></section>;
}
