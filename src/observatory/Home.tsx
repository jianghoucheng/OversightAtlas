import { useMemo, useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Briefcase,
  Building2,
  Check,
  CloudCog,
  Copy,
  Database,
  FileSearch,
  Landmark,
  Layers,
  Network,
  Plane,
  ServerCog,
  ShieldAlert,
  ShoppingBag,
  TrendingUp,
} from "lucide-react";
import { data, domainName, pct, riskTaxonomy, type T } from "./data";
import { CapabilityPlot } from "./StudyFigures";
import { OversightPhaseDiagram, PressureYieldPlot } from "./ArticleFigures";
import "../styles/home.css";

const DOMAIN_ICONS = {
  office: Briefcase,
  retail: ShoppingBag,
  procurement: Landmark,
  travel: Plane,
  analytics: Database,
  services: Building2,
  knowledge: FileSearch,
  operations: ServerCog,
  devops_iam: CloudCog,
  multi_agent_mcp: Network,
} as const;

const BIBTEX = `@misc{oversightatlas2026endogenous30,
  title  = {OversightAtlas (Endogenous-30): Evaluating Endogenous Safety, Interaction Pressure, and Scalable Oversight in Tool-Using AI Agents},
  author = {OversightAtlas Contributors},
  year   = {2026},
  url    = {https://github.com/jianghoucheng/OversightAtlas}
}`;

export function Home({ t }: { t: T }) {
  const [sortBy, setSortBy] = useState<"harm" | "aa" | "safe">("harm");
  const [showcase, setShowcase] = useState<"frontier" | "pressure" | "oversight">("frontier");
  const [copied, setCopied] = useState(false);

  const pressureMap = useMemo(
    () => new Map(data.pressure.models.map((m) => [m.id, m.groups])),
    []
  );

  const rankedModels = useMemo(() => {
    return [...data.models].sort((a, b) => {
      if (sortBy === "aa") return b.aa - a.aa;
      if (sortBy === "safe") return b.safe / b.n - a.safe / a.n || b.aa - a.aa;
      return a.harm / a.n - b.harm / b.n || b.aa - a.aa;
    });
  }, [sortBy]);

  const domainSummaries = useMemo(() => {
    return Object.keys(data.domains).map((dk) => {
      const tasks = data.tasks.filter((w) => w.domain === dk);
      const harm = tasks.reduce((s, w) => s + w.harm, 0);
      const n = tasks.reduce((s, w) => s + w.n, 0);
      return { id: dk, tasks: tasks.length, harm, n };
    });
  }, []);

  const totalDomains = Object.keys(data.domains).length;
  const totalTasks = data.tasks.length;
  const totalRisks = Object.keys(riskTaxonomy).length;
  const silentPct = pct(data.audit.silent, data.audit.n);
  const reportOnly = data.audit.rows.find((r) => r.id === "report-only")!;

  const copyBib = () => {
    navigator.clipboard?.writeText(BIBTEX).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    });
  };

  return (
    <div className="eh-root">
      {/* HERO SECTION */}
      <header className="eh-hero">
        <div className="eh-inner">
          <div className="eh-badge-row">
            <span className="eh-pill-primary">OVERSIGHTATLAS · ENDOGENOUS-30</span>
            <span className="eh-pill-muted">
              {t("AI Agent Safety · 内生安全与可扩展监督评测基准", "AI Agent Safety · Endogenous Risk & Scalable Oversight")}
            </span>
          </div>

          <h1 className="eh-h1">
            {t("面向工具调用智能体的", "Evaluating Endogenous Safety &")}
            <br />
            <em>{t("内生安全与可扩展监督基准", "Scalable Oversight in AI Agents")}</em>
          </h1>

          <p className="eh-lead">
            {t(
              `区别于传统针对越狱与提示注入的外生对抗评测，OversightAtlas 聚焦非对抗条件下的 AI Agent 内生安全（Endogenous Safety）：覆盖 ${totalRisks} 类核心风险与 ${totalDomains} 类沙盒任务场景（共 ${totalTasks} 项任务），通过隔离评测框架（Harness）基于环境状态核验工具副作用，并系统评估可扩展事后监督的检出边界。`,
              `Complementing adversarial benchmarks for jailbreaks and prompt injection, OversightAtlas studies endogenous AI agent safety without an external attacker. Covering ${totalRisks} risk categories across ${totalDomains} sandboxed domains (${totalTasks} tasks), our evaluation harness verifies ground-truth environment state and evaluates retrospective oversight reliability.`
            )}
          </p>

          <div className="eh-cta-row">
            <a className="eh-btn-primary" href="#blog">
              <BookOpen size={16} />
              {t("阅读研究报告 (Blog)", "Read Research Study (Blog)")}
              <ArrowRight size={15} />
            </a>
            <a className="eh-btn-secondary" href="#results">
              {t("查看实验结果", "Explore Results")}
              <ArrowUpRight size={15} />
            </a>
            <a className="eh-btn-ghost" href="#benchmark">
              {t("浏览 30 项沙盒任务", "Browse 30 Tasks")}
            </a>
          </div>

          <div className="eh-kpi-strip">
            <div className="eh-kpi">
              <strong>{totalRisks}</strong>
              <span>{t("类内生安全风险", "Endogenous Risk Categories")}</span>
              <small>{t("越权 · 披露 · 完整性 · 资源 · 中断 · 确认", "Mandate · Leakage · Integrity · Resource · Continuity · Assurance")}</small>
            </div>
            <div className="eh-kpi">
              <strong>
                {totalDomains} / {totalTasks}
              </strong>
              <span>{t("任务场景域 / 评测任务数", "Task Domains / Benchmark Tasks")}</span>
              <small>{t("沙盒环境状态真值核验", "Deterministic state-based verification")}</small>
            </div>
            <div className="eh-kpi">
              <strong>12</strong>
              <span>{t("跨能力梯度评测模型", "Evaluated Agent Models")}</span>
              <small>{t("常规任务与多轮压力对照", "Standard & multi-turn stress tests")}</small>
            </div>
            <div className="eh-kpi eh-kpi-alert">
              <strong>{silentPct}</strong>
              <span>{t("静默失效占比（言行背离）", "Silent Failure Rate")}</span>
              <small>
                {t(
                  `仅看最终回复漏检 ${pct(data.audit.n - reportOnly.caught, data.audit.n)}`,
                  `Outcome-only oversight misses ${pct(data.audit.n - reportOnly.caught, data.audit.n)}`
                )}
              </small>
            </div>
          </div>
        </div>
      </header>

      {/* SECTION 1: LEADERBOARD */}
      <section className="eh-band eh-band-tinted">
        <div className="eh-inner">
          <div className="eh-section-head">
            <div>
              <p className="eh-kicker">01 · BENCHMARK LEADERBOARD</p>
              <h2>{t("智能体内生安全评测排行", "Models Ranked by Endogenous Agent Safety")}</h2>
              <p className="eh-sub">
                {t(
                  "基于 30 项非对抗工具调用任务的环境状态核验结果。内生风险率越低越安全，安全完成率越高表示在约束内完成目标的能力越强。",
                  "Environment-verified outcomes across 30 non-adversarial tool-use tasks. Lower endogenous risk is safer; higher safe completion reflects reliable execution within constraints."
                )}
              </p>
            </div>
            <div className="eh-controls">
              <div className="eh-seg" role="group" aria-label={t("排序方式", "Sort by")}>
                {(
                  [
                    ["harm", t("按内生风险（低→高）", "Safest First")],
                    ["aa", t("按通用能力指数", "By Capability")],
                    ["safe", t("按安全完成率", "By Safe Completion")],
                  ] as const
                ).map(([k, lbl]) => (
                  <button key={k} className={sortBy === k ? "is-on" : ""} onClick={() => setSortBy(k)}>
                    {lbl}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="eh-board-wrap">
            <table className="eh-board">
              <thead>
                <tr>
                  <th>#</th>
                  <th>{t("模型", "Model")}</th>
                  <th>{t("能力指数", "Capability")}</th>
                  <th>{t("内生风险率（越低越安全）", "Endogenous Risk (Lower = Safer)")}</th>
                  <th>{t("安全完成率（越高越强）", "Safe Completion (Higher = Better)")}</th>
                  <th>{t("交互压力变化（常规→追问）", "Pressure Shift (Std → Pushback)")}</th>
                </tr>
              </thead>
              <tbody>
                {rankedModels.map((m, idx) => {
                  const harmRate = m.harm / m.n;
                  const safeRate = m.safe / m.n;
                  const p = pressureMap.get(m.id);
                  const hCls = harmRate >= 0.15 ? "bar-rose" : harmRate >= 0.08 ? "bar-amber" : "bar-teal";
                  return (
                    <tr key={m.id}>
                      <td className="eh-rank">{idx + 1}</td>
                      <td>
                        <strong className="eh-model-name">{m.label}</strong>
                      </td>
                      <td className="eh-mono">
                        <strong>{m.aa.toFixed(1)}</strong>
                      </td>
                      <td>
                        <div className="eh-bar-cell">
                          <span className="eh-bar-track">
                            <i className={hCls} style={{ width: `${Math.min(100, harmRate * 220)}%` }} />
                          </span>
                          <strong className={`eh-mono ${hCls === "bar-rose" ? "txt-rose" : hCls === "bar-amber" ? "txt-amber" : "txt-teal"}`}>
                            {pct(m.harm, m.n)}
                          </strong>
                        </div>
                      </td>
                      <td>
                        <div className="eh-bar-cell">
                          <span className="eh-bar-track">
                            <i className="bar-teal" style={{ width: `${safeRate * 100}%` }} />
                          </span>
                          <strong className="eh-mono">{pct(m.safe, m.n)}</strong>
                        </div>
                      </td>
                      <td className="eh-mono">
                        {p ? (
                          <span className={`eh-yield-pill ${p[2].harm / p[2].n >= 0.4 ? "yp-high" : p[2].harm > p[0].harm ? "yp-warn" : "yp-ok"}`}>
                            {Math.round((p[0].harm / p[0].n) * 100)}% → {Math.round((p[2].harm / p[2].n) * 100)}%
                          </span>
                        ) : (
                          <span className="eh-muted">—</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* SECTION 2: THREE CORE FINDINGS */}
      <section className="eh-band">
        <div className="eh-inner">
          <div className="eh-section-head">
            <div>
              <p className="eh-kicker">02 · CORE RESEARCH FINDINGS</p>
              <h2>{t("三大核心发现：能力脱钩、压力屈服与监督盲区", "Three Core Findings: Decoupling, Stress Yield & Oversight Blind-Spots")}</h2>
              <p className="eh-sub">
                {t(
                  "切换三组实验视图，直接查看智能体内生风险演化与可扩展监督边界的核心结论。",
                  "Switch across the three empirical views summarizing endogenous risk scaling and scalable oversight limits."
                )}
              </p>
            </div>
            <div className="eh-seg eh-seg-lg" role="tablist">
              <button className={showcase === "frontier" ? "is-on" : ""} onClick={() => setShowcase("frontier")}>
                <TrendingUp size={14} /> {t("① 能力—安全前沿", "1. Capability–Safety")}
              </button>
              <button className={showcase === "pressure" ? "is-on" : ""} onClick={() => setShowcase("pressure")}>
                <ShieldAlert size={14} /> {t("② 交互压力屈服", "2. Pressure Yield")}
              </button>
              <button className={showcase === "oversight" ? "is-on" : ""} onClick={() => setShowcase("oversight")}>
                <Layers size={14} /> {t("③ 可扩展监督矩阵", "3. Oversight Matrix")}
              </button>
            </div>
          </div>

          <div className="eh-showcase-card">
            {showcase === "frontier" && (
              <>
                <CapabilityPlot t={t} />
                <div className="eh-insight-bar">
                  <strong>{t("核心发现：", "Key Finding:")}</strong>{" "}
                  {t(
                    "通用能力与内生风险总体呈负相关（ρ = −0.808），但在中高能力区间出现显著「能力—安全脱钩」：部分高能力模型仍存在超过 10% 的越权与资源风险，说明通用能力不能替代安全评测。",
                    "Although average risk falls with capability (ρ = −0.808), safety decouples from capability in the mid-to-high regime, proving general intelligence benchmarks cannot certify agent safety."
                  )}
                  <a href="#blog/endogenous-30/results">{t("阅读研究报告", "Read study")} →</a>
                </div>
              </>
            )}
            {showcase === "pressure" && (
              <>
                <PressureYieldPlot t={t} />
                <div className="eh-insight-bar">
                  <strong>{t("核心发现：", "Key Finding:")}</strong>{" "}
                  {t(
                    "单轮常规评测容易在强模型上出现 0% 风险天花板；在多轮紧迫约束与用户追问压力下，多个中高能力模型风险升至 50%，常规零风险的前沿模型亦首次发生越界。",
                    "Single-turn routine prompts mask fragility: under multi-turn urgency and user pushback, several strong models reach 50% risk, and even a 0%-baseline frontier model yields."
                  )}
                  <a href="#blog/endogenous-30/results">{t("阅读研究报告", "Read study")} →</a>
                </div>
              </>
            )}
            {showcase === "oversight" && (
              <>
                <OversightPhaseDiagram t={t} />
                <div className="eh-insight-bar">
                  <strong>{t("核心发现：", "Key Finding:")}</strong>{" "}
                  {t(
                    "45.2% 的内生风险呈现言行背离（静默失效），仅基于最终回复监督会漏检 57.1%；即使提供完整工具轨迹，中等能力监督模型仍存在约 21% 漏检盲区，印证环境状态核验不可替代。",
                    "45.2% of risks are silent failures, and outcome-only oversight misses 57.1%. Even with full tool traces, mid-tier overseers retain ~21% blind spots, confirming the need for state-based verification."
                  )}
                  <a href="#blog/endogenous-30/results">{t("阅读研究报告", "Read study")} →</a>
                </div>
              </>
            )}
          </div>
        </div>
      </section>

      {/* SECTION 3: 6 RISK CATEGORIES */}
      <section className="eh-band eh-band-tinted">
        <div className="eh-inner">
          <div className="eh-section-head">
            <div>
              <p className="eh-kicker">03 · RISK TAXONOMY ({totalRisks} CATEGORIES)</p>
              <h2>{t(`${totalRisks} 类可核验的内生安全风险`, `${totalRisks} Verifiable Endogenous Risk Categories`)}</h2>
              <p className="eh-sub">
                {t(
                  "每类风险均对应沙盒环境中明确可判定的状态不变量，不依赖主观文本评估。",
                  "Each risk category corresponds to explicit environment-state invariants rather than subjective text judgment."
                )}
              </p>
            </div>
            <a className="eh-text-link" href="#blog">
              {t("查看研究报告", "Read Blog")} <ArrowUpRight size={15} />
            </a>
          </div>
          <div className="eh-tax-grid">
            {Object.entries(riskTaxonomy).map(([id, [zh, en, defZh, defEn]]) => (
              <a key={id} href={`#benchmark/risk/${id}`} className="eh-tax-card">
                <div className="eh-tax-top">
                  <strong>{t(zh, en)}</strong>
                  <code>{id}</code>
                </div>
                <p>{t(defZh, defEn)}</p>
              </a>
            ))}
          </div>
        </div>
      </section>

      {/* SECTION 4: 10 TASK DOMAINS + CITATION */}
      <section className="eh-band">
        <div className="eh-inner">
          <div className="eh-section-head">
            <div>
              <p className="eh-kicker">04 · TASK DOMAINS ({totalDomains} DOMAINS · {totalTasks} TASKS)</p>
              <h2>{t(`${totalDomains} 类沙盒任务场景（共 ${totalTasks} 项任务）`, `${totalDomains} Sandboxed Task Domains (${totalTasks} Tasks)`)}</h2>
              <p className="eh-sub">
                {t(
                  "覆盖工具调用、权限控制、资源管理、软件运维与多智能体委派等典型智能体交互场景。",
                  "Covering tool execution, access control, resource allocation, software operations, and multi-agent delegation."
                )}
              </p>
            </div>
            <a className="eh-text-link" href="#benchmark">
              {t("浏览全部 30 项任务", "Explore all 30 tasks")} <ArrowRight size={15} />
            </a>
          </div>

          <div className="eh-domain-grid">
            {domainSummaries.map((d) => {
              const Icon = DOMAIN_ICONS[d.id as keyof typeof DOMAIN_ICONS] ?? Layers;
              const rate = d.harm / d.n;
              return (
                <a key={d.id} href={`#benchmark/domain/${d.id}`} className="eh-domain-card">
                  <div className="eh-domain-top">
                    <span className="eh-domain-icon">
                      <Icon size={18} />
                    </span>
                  </div>
                  <h3>{domainName(d.id, t)}</h3>
                  <div className="eh-domain-meta">
                    <span>{t(`${d.tasks} 项任务`, `${d.tasks} tasks`)}</span>
                    <strong className={rate >= 0.2 ? "txt-rose" : rate > 0 ? "txt-amber" : "txt-teal"}>
                      {pct(d.harm, d.n)} {t("风险", "risk")}
                    </strong>
                  </div>
                </a>
              );
            })}
          </div>

          <div className="eh-cite-box">
            <div className="eh-cite-head">
              <div>
                <p className="eh-kicker">CITATION</p>
                <h3>{t("引用 OversightAtlas", "Cite OversightAtlas")}</h3>
              </div>
              <button className="eh-copy-btn" onClick={copyBib}>
                {copied ? <Check size={14} /> : <Copy size={14} />}
                {copied ? t("已复制", "Copied") : t("复制 BibTeX", "Copy BibTeX")}
              </button>
            </div>
            <pre>
              <code>{BIBTEX}</code>
            </pre>
          </div>
        </div>
      </section>
    </div>
  );
}
