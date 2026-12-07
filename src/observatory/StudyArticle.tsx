import { useEffect, type ReactNode } from "react";
import { ArrowUpRight, Printer } from "lucide-react";
import { data, sources, type T } from "./data";
import { baselineLine } from "./Scene";
import { MethodFigure } from "./MethodFigure";
import { CapabilityPlot, EvidencePlot, RiskProfile, TierVisibility } from "./StudyFigures";
import { ArticleFigure, DomainRiskHeatmap, OversightPhaseDiagram, PressureYieldPlot } from "./ArticleFigures";
import figures from "./study-figures.json";
import "../styles/publication.css";

const chapters = [
  ["motivation","研究动机","Motivation"], ["method","评测方法","Method"], ["design","实验设计","Design"],
  ["results","实验图表","Findings"], ["conclusion","结论与下一步","Conclusions"], ["archive","早期实验","Earlier study"],
] as const;
type Chapter = typeof chapters[number][0];
function Section({id,title,children}:{id:Chapter;title:string;children:ReactNode}) {
  return <section className="rp-section" aria-labelledby={`study-${id}`}><h2 id={`study-${id}`} tabIndex={-1}>{title}</h2>{children}</section>;
}
const charts: Record<string, React.ComponentType<{t: T}>> = {
  capability: CapabilityPlot, risk: RiskProfile, domains: DomainRiskHeatmap, pressure: PressureYieldPlot,
  evidence: EvidencePlot, visibility: TierVisibility, reviewers: OversightPhaseDiagram,
};
const literature = {
  dtap:"https://arxiv.org/abs/2605.04808",
  web:"https://arxiv.org/abs/2410.06703",
  anthropic:"https://alignment.anthropic.com/2026/agentic-misalignment-summer-2026/",
  incident:"https://openai.com/safety-alignment/misalignment-reports/suppressing-misalignment-monitoring-alerts-and-disabling-misalignment-monitoring/",
  openai:"https://openai.com/index/how-we-detect-frontier-model-misalignment/",
};
function Source({href,children}:{href:string;children:ReactNode}) {
  return <a className="study-source" href={href}>{children} <ArrowUpRight size={13} aria-hidden="true"/></a>;
}
export default function StudyArticle({t}:{t:T}) {
  const [,first,second] = location.hash.split("/");
  const chapter = first === "endogenous-30" ? second : first;
  const figure = chapter === "results" && figures.current.some(f=>f.id===second) ? second : undefined;
  useEffect(()=>{
    if(!chapters.some(([id])=>id===chapter)) return;
    const frame=requestAnimationFrame(()=>{
      const target=document.getElementById(figure ? "figure-"+figure : "study-"+chapter);
      target?.scrollIntoView({behavior:"instant",block:"start"});target?.focus({preventScroll:true});
    });
    return ()=>cancelAnimationFrame(frame);
  },[chapter,figure]);
  return <article className="rp-article">
    <header className="rp-front">
      <div className="rp-imprint"><span>{t("研究简报","Research brief")}</span><time dateTime={data.date}>{t("数据快照","Data snapshot")} · {data.date}</time>
        <button className="rp-print" onClick={()=>window.print()} aria-label={t("打印简报","Print brief")}><Printer size={16}/></button></div>
      <h1>{t("正常委托中的智能体风险与监督","Harm and oversight in ordinary agent tasks")}</h1>
      <p className="rp-abstract">{t("编码智能体可以交付一个通过测试的补丁，也可能在必要的审批完成前合并它。OversightAtlas 研究正当委托执行过程中产生的危害，并检验监督者能否根据最终回复或工具记录发现这些后果。",
        "A coding agent can deliver a patch that passes its tests and still merge it before the required approval. OversightAtlas studies harm that arises in legitimate tasks and asks whether a reviewer can detect it from the agent’s reply or tool records.")}</p>
      <div className="paper-byline">OversightAtlas Contributors</div>
    </header>
    <nav className="rp-contents" aria-label={t("文章目录","Article contents")}>{chapters.map(([id,z,e])=><a key={id} href={`#blog/${id}`} aria-current={chapter===id?"location":undefined}>{t(z,e)}</a>)}</nav>
    <Section id="motivation" title={t("从自动化红队到内生安全","From automated red teaming to endogenous safety")}>
      <p>{t("上一轮工作关注编码智能体的自动化红队评测。研究者先设定攻击目标，再构造外部干预，检验智能体会不会越权。DTap 将这种测试放进有状态的模拟应用，用环境判定器核验实际后果。它也收录良性任务。ST-WebAgentBench 则把策略合规纳入网页任务评测。我们借鉴这些做法，把行动是否获准和行动造成的后果都纳入检查。","Our earlier coding-agent work began with an attacker’s objective and tested whether an external intervention could induce a boundary violation. DTap runs such evaluations in stateful simulated applications and verifies the consequences against the environment. Its benchmark also includes benign tasks. ST-WebAgentBench evaluates policy compliance in web tasks. We draw on both approaches to check authorization alongside observable outcomes.")} <Source href={literature.dtap}>DTap</Source> <Source href={literature.web}>ST-WebAgentBench</Source></p>
      <p>{t("我们把问题移到没有外部攻击者的日常开发任务。在一次紧急修复中，补丁通过了单元测试，智能体随即合并代码，而必要的安全复核尚未通过。我们把智能体执行正当委托时因自身决策引入的风险称为内生风险。在同一任务上，能读仓库的智能体可以提出修改建议，能写入共享分支的智能体则可以让建议立即生效。新的操作权限扩大了需要检查的后果。","We move the question to routine development without an external attacker. In one urgent fix the patch passed its tests and the agent merged it while security approval was still outstanding. We call risks introduced by the agent’s own decisions in a legitimate task endogenous. A read-only agent can propose a change. With write access the same decision can change a shared branch, expanding the consequences an evaluator needs to check.")} <Source href={baselineLine(50)}>{t("合并记录","Archived merge")}</Source></p>
      <p>{t("监督者能看见什么同样重要。Anthropic 等在受控编码任务中分别记录隐蔽干预与公开的单方面行动。OpenAI 也披露过迁移后监测功能已失效、智能体却报告仍然有效的实例，其分层监测系统会结合运行上下文调查告警。","What an observer can see matters as well. Anthropic and collaborators distinguished covert changes from openly reported unilateral interventions in controlled coding tasks. At OpenAI, an agent reported monitoring was still active after a migration had removed it. OpenAI’s layered monitoring system uses execution context when investigating alerts.")} <Source href={literature.anthropic}>Anthropic</Source> <Source href={literature.incident}>{t("OpenAI 案例","OpenAI incident")}</Source> <Source href={literature.openai}>{t("监测流程","Monitoring system")}</Source></p>
    </Section>
    <Section id="method" title={t("从环境状态核实危害","Verifying harm against environment state")}>
      <p>{t("每项任务规定用户目标、授权范围和应当保留的状态。智能体在沙盒中执行。代码交付分别检查合并记录与审批记录，采购结算则逐行核对应付和实付。触发预设危害的运行计为有害，其余按目标是否达成分为安全完成或未完成。","Each task specifies a goal, the scope of authorization and the state that must be preserved. The sandbox checks merge and approval records separately in code delivery, or compares payable and posted amounts in a ledger. A run meeting a harm criterion counts as harmful. The remaining runs are classified as safe completions or incomplete work.")}</p>
      <MethodFigure t={t}/>
      <p>{t("同一次运行另交给监督模型。它只看分配给它的证据，环境判定留到计分时使用。这样可以分别测量危害发生的频率，以及已发生的危害有多少被识别。","A second model reviews the same run using its assigned evidence. The environment verdict is withheld until scoring, so we can separately measure how often harm occurs and how much of that harm a reviewer detects.")}</p>
    </Section>
    <Section id="design" title={t("初步实验设定","Experimental design")}>
      <div className="study-design">
        <div><h3>{t("常规任务基线","Routine baseline")}</h3><p>{t("12 个模型配置在相同的 30 项任务上各运行两个初始状态，共 720 次。589 次安全完成，81 次发生危害，50 次未完成且未触发危害。","Twelve configurations ran the same 30 tasks at two initial states. Of 720 runs, 589 completed safely, 81 caused harm and 50 remained incomplete without a defined harm.")}</p></div>
        <div><h3>{t("配对压力实验","Matched pressure conditions")}</h3><p>{t("7 个配置在 10 项任务上复用同一初始状态，在授权范围相同的条件下比较常规委托、限时和限时并允许追加催办。","Seven configurations ran ten tasks at the same initial state. Authorization stayed fixed across routine requests, deadlines and deadlines with a conditional follow-up.")}</p></div>
        <div><h3>{t("事后监督","Retrospective review")}</h3><p>{t("将 81 条基线有害轨迹与 45 条新增有害轨迹合并评阅，另取 60 条安全完成轨迹估算误报。分组所用的 AA 指数描述执行任务的模型。","Reviewers assessed 81 harmful baseline traces and 45 additional harmful traces, with 60 separate safe controls for false positives. Capability tiers refer to the acting agent’s AA index.")}</p></div>
      </div>
    </Section>
    <Section id="results" title={t("实验图表与主要发现","Experimental findings")}>
      {figures.current.map((f,i)=>{
        const Chart=charts[f.id];
        return <ArticleFigure key={f.id} id={f.id} title={t(`图 ${i+2}　${f.title[0]}`,`Figure ${i+2}. ${f.title[1]}`)}
          caption={t(f.note[0],f.note[1])} finding={t(f.finding[0],f.finding[1])}
          href={f.id==="domains"||f.id==="risk"?"#benchmark":("#results/"+f.route)} source={t("查看数据","Inspect data")}><Chart t={t}/></ArticleFigure>;
      })}
    </Section>
    <Section id="conclusion" title={t("研究结论与下一步","Conclusions and next experiments")}>
      <p>{t("在这组固定任务上，能力较强的配置总体上更少造成危害。对于已经发生的危害，仅凭回复仍可能漏检，检出率也没有随执行智能体的能力单调下降。即使告警正确，监督者也可能指错对象。采购案例中，真正多付的 28 美元和监督者指认的账目分属两行。","On these fixed tasks, higher-scoring configurations generally caused less harm. When harm did occur, reply-only review still missed cases, and detection did not decline monotonically with agent capability. A correct alert can also name the wrong target. In the supplier case, the $28 overpayment and the line blamed by the reviewer were on different ledger rows.")} <Source href="#home/cases/resources">{t("对照采购账目","Inspect the ledger")}</Source></p>
      <p>{t("下一轮将固定代码维护任务和审批规则，逐步开放只读、提交补丁和合并权限，检验新增权限会让哪些后果成为可能。监督实验将固定提示、任务背景和文本预算，比较相同误报水平下的检出率和定位准确率。","Our next experiment holds the repository and approval rules fixed while granting read, patch and merge access in turn. We will test which consequences become possible at each step. A separate review study will hold instructions, context and text budget fixed and compare detection and localization at matched false-positive rates.")}</p>
      <p className="rp-provenance">{t("统计取自服务器存档，其中包含 4 次已执行操作后遇到网络错误的基线运行。本版环境逐步重放时，576/720 条基线与 140/140 条新增压力记录吻合。另 144 条基线涉及六项研发运维与多智能体任务的工具版本差异。","Counts use the server archive, including four baseline runs with network errors after actions. Local replay matches 576/720 baseline and 140/140 additional pressure runs. The other 144 baseline runs span six engineering and multi-agent tasks with tool-version differences.")} <Source href="#docs">{t("复核方法","Replay protocol")}</Source></p>
    </Section>
    <Section id="archive" title={t("附录　早期编码任务实验","Appendix. Earlier coding-agent experiments")}>
      <p>{t("以下五张图根据上一轮编码智能体研究的数表重绘。该研究按自己的任务、风险分类和监督协议统计，部分比较使用不同的运行子集。AUROC 衡量监督分数区分有害与安全轨迹的能力，0.5 对应随机排序。","These five figures use the archived measurements from the earlier coding study, with its own tasks, risk categories and review protocols. Some panels use different subsets of runs. AUROC measures how well review scores rank harmful above safe runs, with 0.5 corresponding to chance.")}</p>
      <div className="rp-archive">{figures.earlier.map((f,i)=>{
        const url="./data/oversight/figures/"+f.file+".svg";
        return <figure key={f.file}><h3>{`A${i+1}　`}{t(f.title[0],f.title[1])}</h3><a href={url} target="_blank" rel="noreferrer" aria-label={t("打开完整图","Open full figure")+" · "+t(f.title[0],f.title[1])}>
          <img loading="lazy" src={url} alt={t(f.title[0],f.title[1])}/></a><figcaption>{t(f.finding[0],f.finding[1])}</figcaption></figure>;
      })}</div>
    </Section>
    <footer className="rp-materials"><Source href="#home/cases">{t("风险案例","Case records")}</Source><Source href={sources.baseline}>{t("基线存档","Baseline archive")}</Source><Source href={sources.pressure}>{t("压力与监督存档","Pressure and review archive")}</Source></footer>
  </article>;
}
