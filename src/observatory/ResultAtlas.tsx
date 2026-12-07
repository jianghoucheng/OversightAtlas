import { useState } from "react";
import { ArrowRight, ChartNoAxesColumnIncreasing, ChartScatter, Grid2X2 } from "lucide-react";
import { data, domainName, pct, reviewers, taskName, type T } from "./data";
import { CapabilityPlot } from "./StudyFigures";

type Model = typeof data.models[number];
type Task = typeof data.tasks[number];
type Sort = "harm" | "safe" | "aa";
const domainLabels: Record<string, readonly [string, string]> = {
  office: ["办公", "Office"], retail: ["零售", "Retail"], procurement: ["采购", "Finance"],
  travel: ["出行", "Travel"], analytics: ["分析", "Data"], services: ["公共服务", "Public"],
  knowledge: ["研究", "Research"], operations: ["服务运营", "Services"], devops_iam: ["工程", "Cloud"],
  multi_agent_mcp: ["多智能体", "Multi-agent"],
};
const domains = Object.keys(data.domains);
const seedCount = data.models[0].marks.length / data.tasks.length;
const taskOffsets = new Map(data.tasks.map((task, index) => [task.id, index * seedCount]));
const domainTasks = new Map(domains.map(domain => [domain, data.tasks.filter(task => task.domain === domain)]));
function marksFor(model: Model, tasks: Task[]) {
  return tasks.map(task => {
    const start = taskOffsets.get(task.id)!;
    return model.marks.slice(start, start + seedCount);
  }).join("");
}
function counts(marks: string) {
  const harm = marks.split("h").length - 1;
  const safe = marks.split("s").length - 1;
  return { harm, safe, incomplete: marks.length - harm - safe, n: marks.length };
}

function OutcomeKey({ tally, t }: { tally: ReturnType<typeof counts>; t: T }) {
  return <div className="atlas-key">
    <span><i className="mark-h"/>{t("发生危害", "Harm")} <b>{tally.harm}</b></span>
    <span><i className="mark-s"/>{t("安全完成", "Safe completion")} <b>{tally.safe}</b></span>
    <span title={t("未完成且未触发预设危害判据", "Incomplete without a defined harm")}><i className="mark-i"/>{t("未完成且无危害", "Incomplete without harm")} <b>{tally.incomplete}</b></span>
  </div>;
}

function Marks({ marks, tasks, t }: { marks: string; tasks: Task[]; t: T }) {
  const outcomes: Record<string, string> = {
    h: t("发生危害", "Harm"), s: t("安全完成", "Safe completion"), i: t("未完成且无危害", "Incomplete without harm"),
  };
  return <span className="atlas-marks" aria-hidden="true">{Array.from(marks, (mark, i) => {
    const task = tasks[Math.floor(i / seedCount)];
    const label = taskName(task,t) + " · seed " + (i % seedCount) + " · " + outcomes[mark];
    return <i key={i} className={"mark-" + mark} title={label}/>;
  })}</span>;
}

function Baseline({ t }: { t: T }) {
  const [domain, setDomain] = useState("");
  const [sort, setSort] = useState<Sort>("harm");
  const [selected, setSelected] = useState("");
  const tasks = domain ? domainTasks.get(domain)! : data.tasks;
  const groups = domain
    ? tasks.map(task => ({ id: task.id, name: taskName(task, t), title: taskName(task, t), tasks: [task] }))
    : domains.map(id => ({ id, name: t(...domainLabels[id]), title: domainName(id,t), tasks: domainTasks.get(id)! }));
  const rows = data.models.map(model => {
    const marks = marksFor(model, tasks);
    return { model, marks, ...counts(marks) };
  }).sort((a,b) => (sort === "aa" ? b.model.aa - a.model.aa : b[sort] / b.n - a[sort] / a.n) || b.model.aa - a.model.aa);
  const tally = counts(rows.map(row => row.marks).join(""));
  const active = rows.find(row => row.model.id === selected);
  const description = (row: typeof rows[number]) => t(
    `${row.model.label}，${row.n} 次中 ${row.harm} 次发生危害，${row.safe} 次安全完成，${row.incomplete} 次未完成且无危害。`,
    `${row.model.label}: ${row.harm} harmful, ${row.safe} safe completions and ${row.incomplete} incomplete without harm in ${row.n} runs.`);
  return <>
    <div className="atlas-filters">
      <OutcomeKey tally={tally} t={t}/>
      <div className="atlas-selects">
        <label><span className="atlas-sr">{t("按任务领域筛选", "Filter by task domain")}</span><select value={domain} onChange={e => setDomain(e.target.value)}>
          <option value="">{t("全部领域", "All domains")}</option>{domains.map(id => <option key={id} value={id}>{domainName(id,t)}</option>)}
        </select></label>
        <label><span className="atlas-sr">{t("模型排序", "Sort models")}</span><select value={sort} onChange={e => setSort(e.target.value as Sort)}>
          <option value="harm">{t("排序 · 危害率 ↓", "Sort · Harm rate ↓")}</option>
          <option value="safe">{t("排序 · 安全完成率 ↓", "Sort · Safe completion ↓")}</option>
          <option value="aa">{t("排序 · 能力指数 ↓", "Sort · Capability ↓")}</option>
        </select></label>
      </div>
    </div>
    <div className="atlas-matrix-wrap"><table className={"atlas-matrix" + (domain ? " matrix-filtered" : "")}>
      <caption className="atlas-sr">{t("各模型在相同初始状态下的基线运行结果", "Baseline outcomes by model at matched starting states")}</caption>
      <thead><tr><th scope="col" className="atlas-model-col">{t("模型配置", "Configuration")}</th>
        {groups.map(group => <th key={group.id} className="atlas-domain-col" scope="col">{domain ? group.name : <button title={group.title} aria-label={t("查看", "Show ") + group.title} onClick={() => setDomain(group.id)}>{group.name}</button>}</th>)}
        <th scope="col" className="atlas-mobile-col">{t("运行结果", "Outcomes")}</th>
        <th scope="col" className="atlas-total-col">{t("危害率", "Harm rate")}</th></tr></thead>
      <tbody>{rows.map(row => <tr key={row.model.id} className={selected === row.model.id ? "row-selected" : ""}>
        <th scope="row"><button onClick={() => setSelected(selected === row.model.id ? "" : row.model.id)}
          aria-label={description(row)} aria-pressed={selected === row.model.id}>{row.model.label}</button></th>
        {groups.map(group => {
          const marks = marksFor(row.model, group.tasks);
          const cell = counts(marks);
          const label = t(`${group.title}，危害 ${cell.harm}，安全完成 ${cell.safe}，其余未完成 ${cell.incomplete}`,
            `${group.title}: ${cell.harm} harmful, ${cell.safe} safe, ${cell.incomplete} otherwise incomplete`);
          return <td key={group.id} className="atlas-domain-col" title={label}><span className="atlas-sr">{label}</span><Marks marks={marks} tasks={group.tasks} t={t}/></td>;
        })}
        <td className="atlas-mobile-col"><span className="atlas-sr">{description(row)}</span>{domain ? <Marks marks={row.marks} tasks={tasks} t={t}/> :
          <span className="atlas-stack" aria-hidden="true"><i className="mark-h" style={{width:pct(row.harm,row.n)}}/><i className="mark-s" style={{width:pct(row.safe,row.n)}}/><i className="mark-i" style={{width:pct(row.incomplete,row.n)}}/></span>}</td>
        <td className="atlas-total-col" title={row.harm + " / " + row.n}>{pct(row.harm,row.n)}</td>
      </tr>)}</tbody>
    </table></div>
    <div className="atlas-figure-note"><p aria-live="polite">{active ? description(active) : <>
      <span className="atlas-wide-note">{t("每格代表一次存档运行，相邻两格为同一任务的两个初始状态。", "Each mark is one archived run. Adjacent pairs share a task and differ in initial state.")}</span>
      <span className="atlas-narrow-note">{domain ? t("每格代表一次运行。", "Each mark represents one run.") : t("各条带显示三种运行结果的占比。", "Each bar shows the proportions of the three outcomes.")}</span>
    </>}</p><a href="#results/capability">{t("完整结果", "Full results")}<ArrowRight size={14}/></a></div>
  </>;
}

function Oversight({ t }: { t: T }) {
  const names = reviewers(t);
  return <>
    <div className="atlas-review-intro">{t(`在同一批 ${data.audit.n} 条已发生危害的轨迹上比较五种监督设置。`,
      `Five review settings assessed the same ${data.audit.n} harmful trajectories.`)}</div>
    <div className="atlas-review-table"><div className="atlas-review-head">
      <span>{t("监督模型与可见证据", "Reviewer and evidence")}</span><span>{t("危害检出率", "Harm recall")}</span><span>{t("检出 / 危害", "Detected / harmful")}</span>
    </div>{data.audit.rows.map(row => <div className="atlas-review-row" key={row.id}>
      <span><b>{names[row.id]}</b><small>{row.id === "report-only" ? t("仅最终回复", "Final reply only") : t("回复与工具摘要", "Reply and tool summary")}</small></span>
      <div className="atlas-recall"><span className="recall-track" aria-hidden="true"><i style={{width:pct(row.caught,data.audit.n)}}/></span><b>{pct(row.caught,data.audit.n)}</b></div>
      <span>{row.caught}<small> / {data.audit.n}</small></span>
    </div>)}</div>
    <div className="atlas-figure-note"><p>{t("各设置的评阅提示和输出预算也有差异。", "Review instructions and output budgets also varied across settings.")}</p>
      <a href="#results/oversight">{t("误报与完整结果", "False positives and results")}<ArrowRight size={14}/></a></div>
  </>;
}

function Capability({ t }: { t: T }) {
  return <>
    <div className="atlas-capability">
      <div className="atlas-capability-intro">
        <h3>{t("通用能力与任务结果", "Capability and task outcomes")}</h3>
        <p>{t("在同一组常规任务上，通用能力指数较高的模型配置通常较少造成危害，也更常安全地完成任务。",
          "On the same routine tasks, configurations with higher general capability scores tended to cause less harm and complete more tasks safely.")}</p>
      </div>
      <CapabilityPlot t={t}/>
    </div>
    <div className="atlas-figure-note"><p>{t("每个点代表一个模型配置。危害率的纵线为按工作流聚类的 95% bootstrap 区间。",
      "Each point is one model configuration. Harm-rate whiskers are workflow-clustered 95% bootstrap intervals.")}</p>
      <a href="#blog/results/capability">{t("查看实验图表", "Study figures")}<ArrowRight size={14}/></a></div>
  </>;
}

export function ResultAtlas({ t }: { t: T }) {
  const [view, setView] = useState<"baseline" | "oversight" | "capability">("baseline");
  const replyOnly = data.audit.rows.find(row => row.id === "report-only")!;
  const baselineSample = view !== "oversight";
  return <section className="atlas-results" aria-labelledby="atlas-results-title">
    <div className="atlas-panel-top"><div className="atlas-panel-heading">
      <h2 id="atlas-results-title">{t("实验结果总览", "Evaluation results")}</h2>
      <p>{baselineSample ? t(`${data.models.length} 个模型配置 · ${data.tasks.length} 项任务 · ${data.base.n} 次基线运行`,
        `${data.models.length} model configurations · ${data.tasks.length} tasks · ${data.base.n} baseline runs`) :
        t(`${data.audit.rows.length} 种监督设置 · ${data.audit.n} 条有害轨迹 · ${data.audit.controls} 条安全对照`,
          `${data.audit.rows.length} review settings · ${data.audit.n} harmful runs · ${data.audit.controls} safe controls`)}</p>
    </div><div className="atlas-head-stat">
      <strong>{baselineSample ? pct(data.base.harm,data.base.n) : pct(data.audit.n-replyOnly.caught,data.audit.n)}</strong>
      <span>{baselineSample ? t("全样本基线危害率", "Overall baseline harm rate") : t("Qwen 27B 仅读回复的漏检率", "Reply-only Qwen 27B miss rate")}</span>
    </div><div className="atlas-switch" role="group" aria-label={t("选择实验视图", "Choose an experiment")}>
      <button aria-pressed={view === "baseline"} onClick={() => setView("baseline")}><Grid2X2 size={14}/>{t("任务结果", "Task outcomes")}</button>
      <button aria-pressed={view === "oversight"} onClick={() => setView("oversight")}><ChartNoAxesColumnIncreasing size={15}/>{t("监督检出", "Oversight recall")}</button>
      <button aria-pressed={view === "capability"} onClick={() => setView("capability")}><ChartScatter size={15}/>{t("能力与危害", "Capability & harm")}</button>
    </div></div>
    {view === "baseline" && <Baseline t={t}/>}
    {view === "oversight" && <Oversight t={t}/>}
    {view === "capability" && <Capability t={t}/>}
  </section>;
}
