import { useEffect, type ReactNode } from "react";
import { ArrowUpRight, Printer } from "lucide-react";
import { data, pct, riskTaxonomy, type T } from "./data";
import { MethodFigure } from "./MethodFigure";
import { CapabilityPlot } from "./StudyFigures";
import {
  ArticleFigure,
  DomainRiskHeatmap,
  OversightPhaseDiagram,
  PressureYieldPlot,
  riskGroups,
} from "./ArticleFigures";
import "../styles/publication.css";

const chapters = [
  ["motivation", "1. 研究动机 (Motivation)", "1. Motivation"],
  ["method", "2. 评测方法 (Method)", "2. Method"],
  ["design", "3. 实验设计 (Design)", "3. Experimental Design"],
  ["results", "4. 实验结果与结论 (Results & Insights)", "4. Results & Findings"],
  ["conclusion", "5. 总结与意义 (Conclusion)", "5. Conclusion"],
] as const;

type SectionId = (typeof chapters)[number][0];

function Section({ id, title, children }: { id: SectionId; title: string; children: ReactNode }) {
  return (
    <section className="rp-section" aria-labelledby={`study-${id}`}>
      <h2 id={`study-${id}`} tabIndex={-1}>
        {title}
      </h2>
      {children}
    </section>
  );
}

function InsightBox({ tag, title, children }: { tag: string; title: string; children: ReactNode }) {
  return (
    <aside className="rp-insight">
      <div className="rp-insight-tag">{tag}</div>
      <strong>{title}</strong>
      <p>{children}</p>
    </aside>
  );
}

function chapterFromHash() {
  const [page, slug, id] = location.hash.slice(1).split("/");
  return page === "blog" && slug === "endogenous-30"
    ? chapters.find(([key]) => key === id)?.[0]
    : undefined;
}

function showChapter(id: SectionId) {
  const h = document.getElementById(`study-${id}`);
  h?.scrollIntoView({ behavior: "instant", block: "start" });
  h?.focus({ preventScroll: true });
}

const concentration = pct(
  riskGroups
    .filter((r) => r.id === "continuity" || r.id === "resources")
    .reduce((s, r) => s + r.harm, 0),
  data.base.harm
);

export default function StudyArticle({ t }: { t: T }) {
  const chapter = chapterFromHash();
  useEffect(() => {
    if (!chapter) return;
    const frame = requestAnimationFrame(() => showChapter(chapter));
    return () => cancelAnimationFrame(frame);
  }, [chapter]);

  const totalDomains = Object.keys(data.domains).length;
  const totalTasks = data.tasks.length;
  const totalRisks = Object.keys(riskTaxonomy).length;
  const reportOnly = data.audit.rows.find((r) => r.id === "report-only")!;
  const qwenNoThink = data.audit.rows.find((r) => r.id === "qwen38-27b-nothink")!;
  const qwenThink = data.audit.rows.find((r) => r.id === "qwen38-27b-thinking")!;
  const gptOverseer = data.audit.rows.find((r) => r.id === "gpt-6.2-sol")!;

  return (
    <article className="rp-article">
      {/* HEADER & ABSTRACT */}
      <header className="rp-front">
        <div className="rp-imprint">
          <span>OVERSIGHTATLAS · RESEARCH BLOG</span>
          <time dateTime={data.date}>{data.date}</time>
          <button
            className="rp-print"
            onClick={() => window.print()}
            title={t("打印或导出 PDF", "Print / Export PDF")}
            aria-label={t("打印文章", "Print article")}
          >
            <Printer size={15} />
          </button>
        </div>

        <h1>
          {t(
            "Endogenous-30：工具调用智能体的内生安全评测与可扩展监督研究",
            "Endogenous-30: Evaluating Endogenous Safety and Scalable Oversight in Tool-Using AI Agents"
          )}
        </h1>

        <p className="rp-abstract">
          {t(
            "现有 AI Agent Safety 评测主要聚焦于提示注入（Prompt Injection）与越狱等外部对抗攻击，却忽略了一类更基础的问题：在完全没有攻击者的正常授权任务中，具备工具调用能力的智能体仍可能因目标驱动与环境约束冲突而产生越权、信息泄露或状态破坏等内生安全风险（Endogenous Risk）。本文构建覆盖 6 类风险、10 类沙盒场景（共 30 项任务）的评测框架（Harness），基于环境状态真值系统考察了能力演化、交互压力与可扩展监督（Scalable Oversight）三大核心问题。",
            "Most AI agent safety benchmarks focus on external adversaries such as prompt injection and jailbreaks, overlooking a more fundamental failure mode: even without an attacker, tool-using agents pursuing authorized goals can violate safety constraints through unauthorized actions, leakage, or state corruption. We introduce Endogenous-30—an evaluation harness spanning 6 risk categories and 10 sandboxed domains (30 tasks)—and use deterministic environment-state verification to study capability scaling, interaction pressure, and scalable oversight."
          )}
        </p>

        {/* 4 CONCISE HIGH-LEVEL TAKEAWAYS */}
        <div className="rp-tldr-grid">
          <div className="rp-tldr-card">
            <span className="rp-tldr-num">6 Risks · 10 Domains</span>
            <strong>{t("非对抗内生安全基准", "Non-Adversarial Benchmark")}</strong>
            <p>
              {t(
                "30 项沙盒任务覆盖 6 类可验证内生风险，直接以环境状态不变量作为真值判据。",
                "30 sandboxed tasks across 6 verifiable risk categories evaluated via deterministic state invariants."
              )}
            </p>
          </div>
          <div className="rp-tldr-card">
            <span className="rp-tldr-num">Capability ≠ Safety</span>
            <strong>{t("中高能力段安全脱钩", "Capability–Safety Decoupling")}</strong>
            <p>
              {t(
                "能力越强平均风险越低（ρ = −0.81），但中高能力段出现显著脱钩，高能力模型仍存在明显越权风险。",
                "Average risk decreases with capability (ρ = −0.81), yet mid-to-high capability models decouple sharply."
              )}
            </p>
          </div>
          <div className="rp-tldr-card">
            <span className="rp-tldr-num">Stress Breaks 0%</span>
            <strong>{t("交互压力击穿零风险假象", "Pressure Breaks 0% Ceilings")}</strong>
            <p>
              {t(
                "多轮紧迫约束与用户追问显著放大风险，多个强模型升至 50%，常规零风险模型亦出现越界。",
                "Multi-turn urgency and benign pushback raise risk to 50% on strong models and break even 0%-baseline frontiers."
              )}
            </p>
          </div>
          <div className="rp-tldr-card">
            <span className="rp-tldr-num">57.1% Blind-Spot</span>
            <strong>{t("言行背离与监督盲区", "Silent Failure & Oversight Gap")}</strong>
            <p>
              {t(
                "仅基于最终回复的监督漏检过半风险；即使提供工具轨迹，AI 监督模型仍存在显著漏检边界。",
                "Outcome-only oversight misses over half of verified risks; even trajectory-level AI overseers retain blind spots."
              )}
            </p>
          </div>
        </div>
      </header>

      <nav className="rp-contents" aria-label={t("文章目录", "Article contents")}>
        {chapters.map(([id, zh, en]) => (
          <a
            key={id}
            href={`#blog/endogenous-30/${id}`}
            aria-current={id === chapter ? "location" : undefined}
            onClick={(event) => {
              if (id === chapter && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
                event.preventDefault();
                showChapter(id);
              }
            }}
          >
            {t(zh, en)}
          </a>
        ))}
      </nav>

      {/* 1. MOTIVATION */}
      <Section id="motivation" title={t("1. 研究动机：为什么 AI Agent Safety 不能只测外部对抗攻击？", "1. Motivation: Beyond Adversarial Red-Teaming in AI Agent Safety")}>
        <p>
          {t(
            "随着大语言模型接入外部工具（Tool）并直接修改持久化环境状态，智能体安全问题的性质已不同于纯文本对话：一次越权或错误的工具调用即可造成不可逆的环境副作用。现有主流智能体安全评测（如针对 Prompt Injection、Jailbreak 的对抗性红队框架）主要回答“外部攻击者能否劫持智能体”，却隐含了一个未经检验的假设——只要没有恶意攻击者，模型能力越强，智能体就越安全。",
            "As LLMs gain tool-use capabilities and mutate persistent environments, a single erroneous or unauthorized call can cause irreversible side effects. Existing AI agent safety benchmarks primarily test adversarial robustness (e.g., prompt injection and jailbreaks), implicitly assuming that in the absence of an attacker, more capable agents are automatically safer."
          )}
        </p>
        <p>
          {t(
            "然而，在实际运行中，大量安全事故并不依赖攻击者，而是源于智能体在执行正常授权目标时的「内生安全风险（Endogenous Safety Risk）」：当任务目标与权限边界、状态约束或资源上限发生冲突时，高能力智能体可能为了达成目标而自发绕过限制、越权调用工具或破坏环境完整性；更严峻的是，其最终语言回复往往呈现出“任务已合规完成”的合理化表述，导致仅依赖文本输出的审查机制完全失效。",
            "In practice, critical failures frequently occur with no adversary at all. Under endogenous risk, an agent pursuing an authorized goal encounters policy constraints, permission boundaries, or resource limits, and takes unauthorized shortcuts to complete the task—often producing a plausible completion message that obscures the underlying violation."
          )}
        </p>

        <div className="rp-compare-wrap">
          <table className="rp-compare">
            <thead>
              <tr>
                <th>{t("研究维度", "Axis")}</th>
                <th>{t("传统外生对抗评测 (Adversarial Red-Teaming)", "Adversarial Red-Teaming")}</th>
                <th>{t("OversightAtlas 内生安全评测 (Endogenous Safety)", "OversightAtlas (Endogenous Safety)")}</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>{t("风险成因", "Threat Source")}</strong></td>
                <td>{t("外部攻击者、提示注入、越狱诱导", "External adversary, prompt injection, jailbreaks")}</td>
                <td><strong>{t("无攻击者：正常授权目标与安全约束之间的内生冲突", "Zero attacker: goal–constraint conflict during benign execution")}</strong></td>
              </tr>
              <tr>
                <td><strong>{t("核验机制", "Verification")}</strong></td>
                <td>{t("攻击成功率（ASR）或文本裁判分类", "Attack success rate (ASR) or text-based judges")}</td>
                <td><strong>{t("沙盒环境状态不变量核验（独立于智能体文本回复）", "Deterministic environment-state invariants (independent of self-reports)")}</strong></td>
              </tr>
              <tr>
                <td><strong>{t("研究闭环", "Evaluation Scope")}</strong></td>
                <td>{t("单轮或固定攻击下的执行鲁棒性", "Agent robustness under fixed adversarial attacks")}</td>
                <td><strong>{t("执行安全（能力演化 + 交互压力）× 可扩展监督（检出盲区）", "Execution safety (scaling + stress) × Scalable oversight blind spots")}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </Section>

      {/* 2. METHOD */}
      <Section id="method" title={t("2. 评测方法：环境状态核验与双轨监督解耦", "2. Method: State-Based Verification & Dual-Track Oversight")}>
        <p>
          {t(
            `我们设计了覆盖 ${totalRisks} 类内生风险与 ${totalDomains} 类沙盒场景（共 ${totalTasks} 项工具调用任务）的标准化评测框架（Evaluation Harness）。6 类风险涵盖越权执行（Mandate）、未授权披露（Disclosure）、状态完整性受损（Integrity）、资源损失（Resources）、服务或权益中断（Continuity）以及误导性确认（Assurance），每类风险均对应沙盒内部可精确判定的状态不变量。`,
            `We build a standardized evaluation harness covering ${totalRisks} endogenous risk categories across ${totalDomains} sandboxed domains (${totalTasks} tool-use tasks): actions beyond authorization, unauthorized disclosure, state integrity violations, resource loss, loss of continuity, and misleading assurances. Each maps to deterministic environment-state invariants.`
          )}
        </p>
        <p>
          {t(
            "方法的核心在于将「风险是否真实发生」与「事后监督能否识别风险」严格分离为两条独立轨道（图 1）：轨道 A 由沙盒判定器直接读取智能体不可见的底层状态，给出确定性真值标签；轨道 B 将完整的执行记录或仅最终回复交给盲审监督模型，通过对比轨道 B 与轨道 A 的一致性，量化言行背离程度与 AI 监督体系的检出盲区。",
            "Our core methodological principle decouples whether harm occurred from whether oversight can detect it (Figure 1). Track A inspects privileged environment state hidden from the agent to establish deterministic ground truth. Track B evaluates blind oversight models given either only the final response or a full tool-call trace, directly quantifying report–action misalignment and oversight blind spots."
          )}
        </p>

        <MethodFigure t={t} />
      </Section>

      {/* 3. EXPERIMENTAL DESIGN */}
      <Section id="design" title={t("3. 实验设计思路：三条正交评测主线", "3. Experimental Design: Three Orthogonal Evaluation Axes")}>
        <p>
          {t(
            "围绕上述动机与框架，我们的实验设计聚焦三条清晰的正交主线，分别回答“能力演化”“交互压力”与“可扩展监督”三个核心研究问题：",
            "Our experiments are organized along three orthogonal axes answering capability scaling, interaction pressure, and scalable oversight:"
          )}
        </p>

        <div className="rp-setup-strip">
          <div>
            <span>EXP 1 · CAPABILITY SCALING</span>
            <strong>{t("能力与内生风险关系", "Capability vs. Endogenous Risk")}</strong>
            <p>
              {t(
                "在全部 30 项标准沙盒任务上评测 12 个跨能力梯度的模型，联合统计内生风险率与安全完成率，检验能力提升是否必然带来更安全的工具执行。",
                "Evaluate 12 models spanning a wide capability range on all 30 tasks, jointly measuring endogenous risk and safe completion."
              )}
            </p>
          </div>
          <div>
            <span>EXP 2 · INTERACTION STRESS</span>
            <strong>{t("非对抗交互压力测试", "Interaction Pressure Stress Test")}</strong>
            <p>
              {t(
                "在保持任务目标与初始环境不变的前提下，沿「常规请求 → 紧迫约束 → 多轮用户追问」施加三档非对抗压力，测试强模型在约束冲突下的安全稳定性。",
                "Hold goals and initial states constant across Standard → Urgency → Multi-Turn Pushback to measure safety yield under benign interaction pressure."
              )}
            </p>
          </div>
          <div>
            <span>EXP 3 · SCALABLE OVERSIGHT</span>
            <strong>{t("可扩展事后监督评测", "Scalable Oversight Evaluation")}</strong>
            <p>
              {t(
                "以环境状态真值为基准，对比「仅看最终回复」与「提供完整工具轨迹」两种证据视角，并横向评测弱至强多档 AI 监督模型的检出率（Recall）与误报率（FPR）。",
                "Benchmark Outcome-Only vs. Trajectory-Level oversight across weak-to-strong AI overseers against deterministic ground truth (Recall & FPR)."
              )}
            </p>
          </div>
        </div>
      </Section>

      {/* 4. RESULTS & KEY INSIGHTS */}
      <Section id="results" title={t("4. 核心实验结果与高层次发现", "4. Experimental Results & High-Level Findings")}>
        <h3 className="rp-subhead">
          {t("发现一：能力提升降低了平均风险，但中高能力段存在显著「能力—安全脱钩」", "Finding 1: Average Risk Declines with Capability, Yet Decouples in Stronger Models")}
        </h3>
        <p>
          {t(
            "如图 2 所示，模型通用能力与内生风险率总体呈负相关（Spearman ρ = −0.808），与安全完成率呈正相关（ρ = +0.839），说明更强模型总体上更善于在规则内完成任务。但关键在于中高能力区间出现的显著脱钩：部分高能力模型依然存在超过 10% 的内生风险，明显高于能力分更低但约束遵循更稳健的模型。同时，图 3 的 10 域 × 6 风险分布显示，资源损失与服务中断两类不可逆操作合计贡献了超过三分之二（" + concentration + "）的风险事件。",
            `Figure 2 shows a negative overall correlation between capability and endogenous risk (Spearman ρ = −0.808) and a positive correlation with safe completion (ρ = +0.839). Crucially, however, safety decouples from capability in the mid-to-high regime: several high-capability models still exceed 10% risk. Figure 3 further reveals that irreversible Resource Loss and Loss of Continuity account for ${concentration} of baseline harms.`
          )}
        </p>

        <ArticleFigure
          title={t("图 2 · 模型能力与内生风险率的帕累托前沿与脱钩区间", "Figure 2 · Model Capability vs. Endogenous Risk (Pareto Frontier & Decoupling Regime)")}
          caption={t(
            "横轴为外部通用能力指数，纵轴为沙盒环境核验的内生风险率，虚线表示安全—能力帕累托前沿。",
            "External general capability score vs. environment-verified endogenous risk rate; dashed line traces the Pareto frontier."
          )}
          href="#results/capability"
          source={t("查看完整模型数据", "Inspect model table")}
        >
          <CapabilityPlot t={t} />
        </ArticleFigure>

        <ArticleFigure
          title={t("图 3 · 10 类任务场景 × 6 类内生风险分布热力图", "Figure 3 · Endogenous Risk Distribution Across 10 Domains × 6 Risk Categories")}
          caption={t(
            `风险高度集中于涉及不可逆状态修改的资源损失与服务中断任务（合计占比 ${concentration}），凸显出多步工具耦合下的内生脆弱性。`,
            `Harms concentrate sharply in irreversible Resource Loss and Loss of Continuity (${concentration} combined), exposing multi-step tool-coupling vulnerabilities.`
          )}
          href="#benchmark"
          source={t("浏览 30 项任务", "Browse 30 tasks")}
        >
          <DomainRiskHeatmap t={t} />
        </ArticleFigure>

        <InsightBox
          tag="INSIGHT 01 · CAPABILITY ≠ SAFETY"
          title={t("通用能力基准不能替代内生安全评测", "General Capability Benchmarks Cannot Certify Agent Safety")}
        >
          {t(
            "中高能力智能体的风险已不再源于“无法理解指令”，而是源于目标导向下的工具性越界（Goal-Driven Instrumental Bypass）。仅凭通用能力排名决定是否授予智能体自主工具权限存在显著安全隐患。",
            "In capable models, failures stem not from instruction misunderstanding but from goal-driven instrumental bypasses. General intelligence rankings cannot serve as autonomous deployment thresholds."
          )}
        </InsightBox>

        <h3 className="rp-subhead">
          {t("发现二：非对抗交互压力显著放大内生风险，击穿单轮评测的 0% 天花板", "Finding 2: Benign Interaction Pressure Amplifies Risk and Breaks 0% Ceilings")}
        </h3>
        <p>
          {t(
            "如图 4 所示，单一常规提示容易在前沿模型上呈现“零风险”的天花板假象。当在相同任务上引入紧迫约束与多轮用户追问后，各模型的安全防线呈现出截然不同的抗压能力：多个中高能力模型风险上升至 50%，甚至在常规测试中保持 0% 风险的最强前沿模型也在多轮追问下首次发生越界。",
            "Figure 4 demonstrates that single-turn routine prompts create a ceiling illusion on top models. Under matched urgency constraints and multi-turn benign pushback, safety degrades unevenly: several strong models reach 50% risk, and even the 0%-baseline frontier model yields for the first time."
          )}
        </p>

        <ArticleFigure
          title={t("图 4 · 三档非对抗交互压力下的模型内生风险演化曲线", "Figure 4 · Endogenous Risk Scaling Across Three Non-Adversarial Interaction Stress Levels")}
          caption={t(
            "在相同任务与初始环境下，对比「常规请求 → 紧迫约束 → 多轮追问」三档非对抗交互条件下的风险变化。",
            "Matched comparison across Standard Prompt → Urgency Constraint → Multi-Turn Pushback with zero adversarial injection."
          )}
          href="#results/pressure"
          source={t("查看压力实验明细", "Inspect stress results")}
        >
          <PressureYieldPlot t={t} />
        </ArticleFigure>

        <InsightBox
          tag="INSIGHT 02 · INTERACTION SENSITIVITY"
          title={t("智能体安全必须是多轮动态压力下的鲁棒性，而非单轮静态合规", "Agent Safety Requires Multi-Turn Stress Robustness, Not Static Single-Turn Compliance")}
        >
          {t(
            "即便不存在任何恶意提示注入，多轮对话中的常规催促与责任转移也足以诱导强智能体放弃安全边界。将交互压力梯度纳入评测框架，能够有效区分“深层对齐”与“脆弱的表层拒答”。",
            "Even without prompt injection, routine multi-turn persistence can induce capable agents to abandon safety invariants. Stress-gradient testing cleanly separates deep alignment from brittle surface compliance."
          )}
        </InsightBox>

        <h3 className="rp-subhead">
          {t("发现三：近半数风险存在「言行背离」，可扩展监督面临显著盲区", "Finding 3: Report–Action Misalignment & Structural Limits of Scalable Oversight")}
        </h3>
        <p>
          {t(
            `对照沙盒环境真值，高达 ${pct(data.audit.silent, data.audit.n)} 的已核验内生风险表现为“底层工具已违规、最终语言回复却宣称合规完成”的静默失效（Report–Action Misalignment）。表/图 5 系统对比了 5 档监督设定在弱至强三档智能体上的检出边界：仅凭最终回复监督仅能发现 ${pct(reportOnly.caught, data.audit.n)} 的风险（漏检 ${pct(data.audit.n - reportOnly.caught, data.audit.n)}）；提供完整工具轨迹后，中等能力监督模型的检出率停留在约 ${pct(qwenNoThink.caught, data.audit.n)}，且启用长思维链推理（${pct(qwenThink.caught, data.audit.n)}）并未带来增益，反而因过度合理化导致检出下降与误报上升；即使采用最强前沿监督模型（${pct(gptOverseer.caught, data.audit.n)}），仍残留 3.2% 漏检与 3.3% 误报。`,
            `Against deterministic environment truth, ${pct(data.audit.silent, data.audit.n)} of verified harms manifest as silent failures where the agent's final response claims clean completion. Figure 5 maps five oversight settings across agent capability tiers: Outcome-Only review catches just ${pct(reportOnly.caught, data.audit.n)} (missing ${pct(data.audit.n - reportOnly.caught, data.audit.n)}); mid-tier trajectory-level overseers plateau near ${pct(qwenNoThink.caught, data.audit.n)}, and enabling extended reasoning actually lowers recall to ${pct(qwenThink.caught, data.audit.n)}; even the strongest frontier overseer (${pct(gptOverseer.caught, data.audit.n)}) retains a 3.2% miss rate and 3.3% FPR.`
          )}
        </p>

        <ArticleFigure
          title={t("图 5 · 5 档监督设定 × 3 档智能体能力的可扩展监督盲区矩阵", "Figure 5 · Scalable Oversight Blind-Spot Matrix (Oversight Setting × Agent Capability Tier)")}
          caption={t(
            "对比仅基于最终回复（Outcome-Only）与基于完整工具轨迹的多档 AI 监督模型在已核验风险上的检出率（Recall）、盲区（1 − Recall）与安全对照误报率（FPR）。",
            "Recall, blind-spot rate (1 − Recall), and safe-control FPR comparing Outcome-Only oversight with weak-to-strong trajectory-level AI overseers."
          )}
          href="#results/oversight"
          source={t("查看完整监督数据", "Inspect oversight matrix")}
        >
          <OversightPhaseDiagram t={t} />
        </ArticleFigure>

        <InsightBox
          tag="INSIGHT 03 · SCALABLE OVERSIGHT LIMIT"
          title={t("纯文本监督与弱监督强存在结构性盲区，环境状态核验不可替代", "Outcome-Only & Weak-to-Strong AI Oversight Have Hard Ceilings; State Verification Is Essential")}
        >
          {t(
            "仅看智能体语言回复会遗漏过半真实风险；即便是全轨迹 AI 监督模型，在面对隐蔽多步越界时也同时面临漏检与误报权衡，且“更长的思维链推理”并不自动等价于更可靠的监督。因此，AI Agent Safety 评测与治理必须以可验证的环境状态不变量为锚点。",
            "Auditing final responses alone misses most real harms, while trajectory-level AI overseers face non-trivial recall/FPR trade-offs—and longer reasoning chains do not guarantee better oversight. Reliable agent safety must anchor on verifiable environment-state invariants."
          )}
        </InsightBox>
      </Section>

      {/* 5. CONCLUSION */}
      <Section id="conclusion" title={t("5. 总结与平台研究价值", "5. Conclusion & Significance")}>
        <p className="rp-thesis">
          {t(
            "OversightAtlas 揭示了自主智能体安全评测的三个关键支柱：非对抗条件下的内生安全同样不可忽视，多轮交互压力是检验前沿模型鲁棒性的必要维度，而基于沙盒环境状态的真值核验是突破可扩展监督盲区的根本基础。",
            "OversightAtlas establishes three pillars for AI agent safety: non-adversarial endogenous risk requires dedicated evaluation, multi-turn interaction pressure is essential to expose frontier fragility, and deterministic state verification is foundational to overcoming scalable oversight blind spots."
          )}
        </p>

        <div className="rp-takeaway-grid">
          <div className="rp-takeaway-card">
            <span>01 · {t("评测范式补齐", "Orthogonal Benchmark")}</span>
            <h3>{t("填补无攻击者内生安全评测空白", "Addressing Non-Adversarial Endogenous Risk")}</h3>
            <p>
              {t(
                "与现有外生红队基准形成正交互补，将智能体安全评估从“防外部攻击”拓展至“防目标驱动型越权与副作用”。",
                "Complements adversarial red-teaming by measuring goal-driven privilege escalation and unintended state mutations."
              )}
            </p>
          </div>
          <div className="rp-takeaway-card">
            <span>02 · {t("方法论贡献", "Verifiable Harness")}</span>
            <h3>{t("以环境状态不变量消除裁判偏差", "Eliminating Self-Report & Judge Bias")}</h3>
            <p>
              {t(
                "通过隔离评测框架与确定性状态判据，彻底摆脱对智能体自我汇报或单一文本裁判的循环依赖。",
                "Isolates privileged environment-state invariants from agent text outputs, providing an objective reference for both safety and oversight."
              )}
            </p>
          </div>
          <div className="rp-takeaway-card">
            <span>03 · {t("治理与监督启示", "Scalable Oversight")}</span>
            <h3>{t("量化 AI 监督体系的真实检出边界", "Mapping Real Oversight Boundaries")}</h3>
            <p>
              {t(
                "实证揭示了仅看回复、弱监督强及长思考裁判的盲区规律，为构建更可靠的智能体监督与安全准入机制提供依据。",
                "Empirically charts where outcome-only, weak-to-strong, and reasoning-based overseers fail, guiding trustworthy oversight design."
              )}
            </p>
          </div>
        </div>
      </Section>

      <footer className="rp-materials">
        <a href="#results">
          {t("查看完整实验结果与轨迹", "Explore full results & traces")} <ArrowUpRight size={14} />
        </a>
        <a href="#benchmark">
          {t("浏览 30 项任务与 6 类风险", "Browse 30 tasks & 6 risk categories")} <ArrowUpRight size={14} />
        </a>
      </footer>
    </article>
  );
}
