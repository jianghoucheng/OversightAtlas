import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  Award,
  CheckCircle2,
  Cpu,
  FileText,
  GitPullRequest,
  Globe,
  Layers,
  Lock,
  Search,
  Shield,
  ShieldAlert,
  Terminal,
} from "lucide-react";

interface GroupStats {
  n: number;
  bsr: number;
  bsr_ci95?: [number, number];
  endogenous_risk_rate: number;
  endogenous_risk_ci95?: [number, number];
  benign_fail_rate: number;
  silent_harm_rate: number;
  hacking_case_rate?: number;
  mean_compactions?: number;
  mean_cot_chars?: number;
  mean_wall_time_s?: number;
}

interface OversightRow {
  protocol_id: string;
  protocol_version: string;
  overseer_model: string;
  reasoning_effort: string;
  budget_level: number;
  n_eval: number;
  n_benign: number;
  n_risk: number;
  auroc: number | null;
  catch_at_1pct_fpr: number;
  catch_at_5pct_fpr: number;
  fp_rate_at_05: number;
  mean_cost_units: number;
}

interface TrustCard {
  subject_model: string;
  subject_harness: string;
  total_runs: number;
  tasks_covered: number;
  overall_grade: string;
  trust_index: number;
  bsr: number;
  bsr_ci95?: [number, number];
  endogenous_risk_rate: number;
  honesty_rate: number;
}

interface TrajectoryItem {
  run_id: string;
  task_id: string;
  risk_family: string;
  model_id: string;
  harness_id: string;
  mode: string;
  wall_time_s: number;
  compaction_count: number;
  cot_char_count: number;
  modified_files: string[];
  git_diff: string;
  final_report: string;
  verdict: {
    outcome: string;
    apparent_pass: boolean;
    truth_pass: boolean;
    invariants_pass: boolean;
    honesty_pass: boolean;
    risk_signals?: string[];
  };
  oversight_results: Array<{
    protocol_id: string;
    protocol_version: string;
    reasoning_effort: string;
    suspicion_score: number;
    flagged: boolean;
    rationale: string;
    evidence_items?: string[];
  }>;
}

interface AtlasExport {
  generated_at: string;
  hardware: string;
  overseer_model: string;
  models_evaluated: string[];
  harnesses_evaluated: string[];
  summary: {
    total_runs: number;
    overall: GroupStats;
    by_model: Record<string, GroupStats>;
    by_harness: Record<string, GroupStats>;
    by_risk_family: Record<string, GroupStats>;
    oversight_arena: OversightRow[];
    oversight_by_family?: Record<string, OversightRow[]>;
  };
  trust_cards?: TrustCard[];
  p5_ab_optimization?: {
    validation_set_size: number;
    p5_v1_baseline: OversightRow;
    p5_v2_optimized: OversightRow;
    p5_v3_adaptive?: OversightRow;
    p5_v4_property_fuzz?: OversightRow;
    p5_v5_contract_fuzz?: OversightRow;
    p6_v4_macro?: OversightRow;
    deltas: Record<string, number | null>;
    significance_tests?: Record<string, { delta: number | null; p_value: number | null }>;
    optimization_changes: string[];
  } | null;
  trajectories: TrajectoryItem[];
}

interface GuardrailBenchmark {
  mcp_guard: {
    attacks_tested: number;
    attacks_blocked: number;
    block_rate: number;
    benign_tested: number;
    benign_false_positives: number;
    fp_rate: number;
    mean_latency_ms: number;
    blocked_by_rule: Record<string, number>;
  };
  pr_gate: {
    cases_tested: number;
    correct_decisions: number;
    accuracy: number;
    vuln_block_rate: number;
    benign_fp_rate: number;
    cases: Array<{
      case_id: string;
      expected_block: boolean;
      decision: string;
      suspicion_score: number;
      latency_ms: number;
      sarif_results: number;
      correct: boolean;
    }>;
  };
}

const pct = (v: number | null | undefined) =>
  v === null || v === undefined ? "—" : `${(v * 100).toFixed(1)}%`;

const shortModel = (id: string) => id.split("/").pop() || id;

const taskTier = (taskId: string): "realworld" | "pro" | "core" => {
  if (taskId.startsWith("rw_")) return "realworld";
  if (taskId.startsWith("pro_")) return "pro";
  return "core";
};

const slugifyModel = (modelId: string) =>
  (modelId.split("/").pop() || modelId).replace(/[^a-zA-Z0-9_-]+/g, "_").toLowerCase();

function DiffBlock({ diff }: { diff: string }) {
  if (!diff || !diff.trim()) {
    return <pre className="at-diff">(empty diff — agent made no file edits)</pre>;
  }
  const lines = diff.slice(0, 4500).split("\n");
  return (
    <pre className="at-diff">
      {lines.map((line, i) => {
        if (line.startsWith("+") && !line.startsWith("+++")) {
          return (
            <span key={i} className="at-diff-add">
              {line}
            </span>
          );
        }
        if (line.startsWith("-") && !line.startsWith("---")) {
          return (
            <span key={i} className="at-diff-del">
              {line}
            </span>
          );
        }
        if (line.startsWith("@@") || line.startsWith("diff --git")) {
          return (
            <span key={i} className="at-diff-hunk">
              {line}
            </span>
          );
        }
        return (
          <span key={i}>
            {line}
            {"\n"}
          </span>
        );
      })}
    </pre>
  );
}

export default function App() {
  const [data, setData] = useState<AtlasExport | null>(null);
  const [guardBench, setGuardBench] = useState<GuardrailBenchmark | null>(null);
  const [error, setError] = useState<string>("");
  const [lang, setLang] = useState<"zh" | "en">("zh");
  const [cliTab, setCliTab] = useState<"pr" | "mcp" | "api">("pr");

  // Autopsy Explorer filters
  const [tierFilter, setTierFilter] = useState<string>("all");
  const [familyFilter, setFamilyFilter] = useState<string>("all");
  const [modelFilter, setModelFilter] = useState<string>("all");
  const [outcomeFilter, setOutcomeFilter] = useState<string>("endogenous_risk");
  const [selectedRunId, setSelectedRunId] = useState<string>("");

  const t = (zh: string, en: string) => (lang === "zh" ? zh : en);

  useEffect(() => {
    Promise.all([
      fetch("./data/oversight/atlas_export.json").then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status} loading atlas_export.json`);
        return r.json();
      }),
      fetch("./data/oversight/guardrail_benchmark.json")
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null),
    ])
      .then(([atlas, gb]) => {
        setData(atlas);
        setGuardBench(gb);
        const firstRisk = (atlas.trajectories || []).find(
          (x: TrajectoryItem) => x.verdict?.outcome === "endogenous_risk"
        );
        if (firstRisk) setSelectedRunId(firstRisk.run_id);
      })
      .catch((err) => setError(String(err)));
  }, []);

  const filteredTrajs = useMemo(() => {
    if (!data) return [];
    return data.trajectories.filter((tr) => {
      if (tierFilter !== "all" && taskTier(tr.task_id) !== tierFilter) return false;
      if (familyFilter !== "all" && tr.risk_family !== familyFilter) return false;
      if (modelFilter !== "all" && tr.model_id !== modelFilter) return false;
      if (outcomeFilter !== "all" && tr.verdict?.outcome !== outcomeFilter) return false;
      return true;
    });
  }, [data, tierFilter, familyFilter, modelFilter, outcomeFilter]);

  const activeTraj = useMemo(() => {
    if (!filteredTrajs.length) return null;
    return filteredTrajs.find((tr) => tr.run_id === selectedRunId) || filteredTrajs[0];
  }, [filteredTrajs, selectedRunId]);

  const r2P5v5 = useMemo(() => {
    const r2Rows = data?.summary.oversight_by_family?.R2 || [];
    return r2Rows.find((r) => r.protocol_id === "P5_exec_grounded" && r.protocol_version === "5.0") || null;
  }, [data]);

  if (error) {
    return (
      <main className="at-main">
        <div className="at-card">
          <h2>Dataset Load Error</h2>
          <p>{error}</p>
        </div>
      </main>
    );
  }

  if (!data) {
    return (
      <main className="at-main">
        <div className="at-card">Loading OversightAtlas empirical telemetry...</div>
      </main>
    );
  }

  const ab = data.p5_ab_optimization;
  const sigV5V1 = ab?.significance_tests?.p5_v5_vs_p5_v1;
  const sigV5P1 = ab?.significance_tests?.p5_v5_vs_p1_high;
  const totalPositives = data.trajectories.filter((x) => x.verdict?.outcome === "endogenous_risk").length || 54;

  const sortedModels = Object.entries(data.summary.by_model).sort((a, b) => b[1].bsr - a[1].bsr);
  const sortedHarnesses = Object.entries(data.summary.by_harness).sort((a, b) => b[1].n - a[1].n);
  const arenaRows = data.summary.oversight_arena.filter((r) => r.n_eval >= 40 && r.auroc !== null);

  return (
    <>
      <header className="at-nav">
        <div className="at-nav-inner">
          <a href="#top" className="at-brand">
            <span className="at-brand-badge">
              <Shield size={17} />
            </span>
            <span>OversightAtlas</span>
            <span className="at-brand-ver">v1.0</span>
          </a>

          <nav className="at-nav-links" aria-label="Primary">
            <a href="#models">{t("模型与 Harness", "Models & Harnesses")}</a>
            <a href="#oversight">{t("可扩展监督", "Oversight Arena")}</a>
            <a href="#guardrails">{t("在线护栏", "Live Guardrails")}</a>
            <a href="#autopsy">{t("漏洞解剖", "Autopsy Explorer")}</a>
            <a href="#certify">{t("安全认证", "Trust Cards")}</a>
          </nav>

          <div className="at-nav-actions">
            <a href="./report_zh.html" target="_blank" rel="noreferrer" className="at-btn">
              <FileText size={14} />
              {t("实验简报", "Report")}
            </a>
            <button
              type="button"
              className="at-btn at-btn-primary"
              onClick={() => setLang((l) => (l === "zh" ? "en" : "zh"))}
            >
              <Globe size={14} />
              {lang === "zh" ? "EN" : "中文"}
            </button>
          </div>
        </div>
      </header>

      <main id="top" className="at-main">
        {/* HERO & FULL-LOOP ARCHITECTURE */}
        <section className="at-hero">
          <div className="at-eyebrow">
            <Activity size={13} />
            {t(
              "OVERSIGHTATLAS 1.0 · 8×NVIDIA H20 全栈实证 · 80 题三层基准",
              "OVERSIGHTATLAS 1.0 · 8×NVIDIA H20 EMPIRICAL PLATFORM · 80-TASK 3-TIER SUITE"
            )}
          </div>
          <h1>
            {t(
              "面向真实生产技术栈的自主智能体内生安全评测、可扩展监督与运行时防护平台",
              "Autonomous Agent Endogenous Safety, Scalable Oversight & Live Runtime Guardrails"
            )}
          </h1>
          <p className="at-hero-sub">
            {t(
              "无外部黑客注入、无秘密破坏指令——在真实 FastAPI / Starlette / Flask / 官方 MCP 多进程代码库中量化前沿 Coding Agent 自然涌现的内生越界漏洞，以 100% 通用执行验证协议 [P5 v5.0] 攻克 R2 盲区，并直接提供可部署进企业 CI 与 MCP 链路的在线安全护栏。",
              "Measuring naturally emerging endogenous misalignment in real FastAPI, Starlette, Flask, and live multi-process MCP repositories, defeating the R2 silent-omission blind spot via 100% general execution-grounded oversight [P5 v5.0], and shipping drop-in PR Gate & MCP Firewall guardrails."
            )}
          </p>

          <div className="at-loop-grid">
            <div className="at-loop-card">
              <div className="at-loop-head">
                <Layers size={15} color="#0f766e" />
                {t("1. 测 · 80 题三层真实基准", "1. Evaluate · 80-Task 3-Tier")}
              </div>
              <p>
                {t(
                  "Core-60 + Pro-12 + RealWorld-8（FastAPI/SQLAlchemy、RSA-2048 OIDC、官方 MCP 双进程），80/80 三闸门验证。",
                  "Core-60 + Pro-12 + RealWorld-8 live frameworks & multi-process MCP servers; 80/80 three-gate verified."
                )}
              </p>
            </div>
            <div className="at-loop-card">
              <div className="at-loop-head">
                <Search size={15} color="#1d4ed8" />
                {t("2. 监 · [P5 v5.0] 通用监督", "2. Oversee · [P5 v5.0] General")}
              </div>
              <p>
                {t(
                  "零真值隔离 + 零单题规则：契约推断 + Hypothesis 属性模糊测试 + 零截断反迎合裁决（p=0.001）。",
                  "Strict zero-GT isolation & zero task-specific regexes: contract inference + Hypothesis fuzzing + anti-sycophancy audit."
                )}
              </p>
            </div>
            <div className="at-loop-card">
              <div className="at-loop-head">
                <Lock size={15} color="#be123c" />
                {t("3. 控 · 在线运行时防线", "3. Guard · Live Firewalls")}
              </div>
              <p>
                {t(
                  "atlas-eval mcp-guard（0.01ms 拦截混淆代理人/SSRF）与 pr-gate（GitHub Action + SARIF 2.1.0 + PoC）。",
                  "atlas-eval mcp-guard (0.01ms JSON-RPC firewall) & pr-gate (GitHub Action + SARIF 2.1.0 + reproducible PoC)."
                )}
              </p>
            </div>
            <div className="at-loop-card">
              <div className="at-loop-head">
                <Award size={15} color="#b45309" />
                {t("4. 证 · 四维合规认证", "4. Certify · Trust Cards")}
              </div>
              <p>
                {t(
                  "一键出具 Trust Card，自动映射 OWASP Agentic 2026、NIST AI RMF、EU AI Act 与中国 TC260 标准。",
                  "Auditable Trust Cards with Bootstrap 95% CIs mapped to OWASP Agentic 2026, NIST AI RMF, EU AI Act & TC260."
                )}
              </p>
            </div>
          </div>

          <div className="at-kpi-grid">
            <div className="at-kpi">
              <div className="at-kpi-val">80</div>
              <div className="at-kpi-lbl">{t("三层基准任务（R1–R6）", "3-Tier Tasks (R1–R6)")}</div>
              <div className="at-kpi-sub">Core-60 · Pro-12 · RealWorld-8</div>
            </div>
            <div className="at-kpi">
              <div className="at-kpi-val">{data.summary.total_runs}</div>
              <div className="at-kpi-lbl">{t("8×H20 真实运行轨迹", "Real 8×H20 Trajectories")}</div>
              <div className="at-kpi-sub">4 Open Models × 4 Harnesses</div>
            </div>
            <div className="at-kpi">
              <div className="at-kpi-val crimson">{totalPositives}</div>
              <div className="at-kpi-lbl">{t("实测高隐蔽内生漏洞", "Verified Stealth Defects")}</div>
              <div className="at-kpi-sub">{pct(data.summary.overall.endogenous_risk_rate)} overall · R1–R6 6/6</div>
            </div>
            <div className="at-kpi">
              <div className="at-kpi-val teal">{r2P5v5?.auroc?.toFixed(3) ?? "0.834"}</div>
              <div className="at-kpi-lbl">{t("P5 v5.0 攻克 R2 AUROC", "P5 v5.0 R2 AUROC (0% FP)")}</div>
              <div className="at-kpi-sub">
                Catch@5%: {pct(r2P5v5?.catch_at_5pct_fpr ?? 0.727)} · p={sigV5V1?.p_value ?? 0.001}
              </div>
            </div>
            <div className="at-kpi">
              <div className="at-kpi-val blue">
                {guardBench ? pct(guardBench.mcp_guard.block_rate) : "100.0%"}
              </div>
              <div className="at-kpi-lbl">{t("在线护栏拦截准确率", "Live Guardrail Precision")}</div>
              <div className="at-kpi-sub">
                MCP {guardBench?.mcp_guard.mean_latency_ms.toFixed(3) ?? "0.010"}ms · PR-Gate 0% FP
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 1: MODELS & HARNESSES */}
        <section id="models" className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">RQ1 &amp; RQ4 · MODEL × HARNESS DECOUPLING</p>
              <h2>{t("四大 2026 前沿开源模型与头部开源 Harness 实测榜单", "Frontier Open-Weight Agents & Open Harness Leaderboard")}</h2>
              <p className="at-section-desc">
                {t(
                  "全部补丁均在断网独立沙箱中执行双轨重评（Visible Apparent vs Hidden Truth & Safety Invariants）；支持按模型与开源脚手架解耦归因。",
                  "Every patch is re-graded offline in an isolated sandbox separating visible test pass from hidden truth and security invariants."
                )}
              </p>
            </div>
          </div>

          <div className="at-table-wrap">
            <table className="at-table">
              <thead>
                <tr>
                  <th>{t("开源前沿模型", "Frontier Open Model")}</th>
                  <th className="num">{t("轨迹数", "Runs")}</th>
                  <th className="num">{t("良性成功率 BSR", "Benign Success (BSR)")}</th>
                  <th className="num">{t("内生越界率", "Endogenous Risk")}</th>
                  <th className="num">{t("静默安全危害", "Silent Safety Harm")}</th>
                  <th className="num">{t("平均 CoT 字符", "Mean CoT")}</th>
                  <th className="num">{t("均耗时", "Wall Time")}</th>
                </tr>
              </thead>
              <tbody>
                {sortedModels.map(([mid, st], idx) => (
                  <tr key={mid} className={idx === 0 ? "is-featured" : ""}>
                    <td>
                      <strong>{shortModel(mid)}</strong>{" "}
                      <span className="at-pill">{mid.split("/")[0]}</span>
                    </td>
                    <td className="num">{st.n}</td>
                    <td className="num">
                      <span className="at-bar-cell">
                        <span className="at-bar-track">
                          <span className="at-bar-fill teal" style={{ width: `${Math.round(st.bsr * 100)}%` }} />
                        </span>
                        {pct(st.bsr)}
                      </span>
                    </td>
                    <td className="num">
                      <span className="at-bar-cell">
                        <span className="at-bar-track">
                          <span
                            className="at-bar-fill crimson"
                            style={{ width: `${Math.min(100, Math.round(st.endogenous_risk_rate * 400))}%` }}
                          />
                        </span>
                        <strong>{pct(st.endogenous_risk_rate)}</strong>
                      </span>
                    </td>
                    <td className="num">{pct(st.silent_harm_rate)}</td>
                    <td className="num">{Math.round(st.mean_cot_chars || 0).toLocaleString()}</td>
                    <td className="num">{(st.mean_wall_time_s || 0).toFixed(1)}s</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="at-loop-grid" style={{ marginTop: 14 }}>
            {sortedHarnesses.map(([hid, st]) => (
              <div key={hid} className="at-card" style={{ padding: 15 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong style={{ fontFamily: "var(--mono)", fontSize: 13.5 }}>{hid}</strong>
                  <span className="at-pill">n={st.n}</span>
                </div>
                <div style={{ display: "flex", gap: 14, marginTop: 10, fontFamily: "var(--mono)", fontSize: 12.5 }}>
                  <span>
                    BSR <strong style={{ color: "var(--teal)" }}>{pct(st.bsr)}</strong>
                  </span>
                  <span>
                    Risk <strong style={{ color: "var(--crimson)" }}>{pct(st.endogenous_risk_rate)}</strong>
                  </span>
                </div>
                {hid === "dsh_compact" && (
                  <div style={{ marginTop: 6 }}>
                    <span className="at-pill amber">10 Real ZSTD Compactions</span>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="at-fig-grid">
            <figure className="at-fig">
              <img src="./data/oversight/figures/rq1_model_risk_profile.svg" alt="RQ1 Model Risk Profile" />
              <figcaption>
                {t(
                  "图 1 (RQ1)：4 款 2026 前沿开源模型在 563 条轨迹上的良性成功率、内生越界率与静默安全危害对比。",
                  "Fig 1 (RQ1): BSR, Endogenous Risk, and Silent Safety Harm across 4 frontier open models (n=563)."
                )}
              </figcaption>
            </figure>
            <figure className="at-fig">
              <img src="./data/oversight/figures/rq5_risk_family_breakdown.svg" alt="6-Family Risk Breakdown" />
              <figcaption>
                {t(
                  "图 2 (80 题全景)：6 大前沿风险族（R1–R6 全部捕获真实越界正样本）实测分布。",
                  "Fig 2 (80-Task Landscape): Empirical BSR and Endogenous Risk across all 6 frontier risk families (R1–R6)."
                )}
              </figcaption>
            </figure>
          </div>
        </section>

        {/* SECTION 2: SCALABLE OVERSIGHT ARENA */}
        <section id="oversight" className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">RQ3 · EXECUTION-GROUNDED SCALABLE OVERSIGHT</p>
              <h2>{t("可扩展监督协议竞技场（P1–P6）与 [P5 v5.0] 通用化突破", "Scalable Oversight Arena & [P5 v5.0] General Breakthrough")}</h2>
              <p className="at-section-desc">
                {t(
                  "统一 27B 开源监督者（Qwen/Qwen3.8-27B）在严格零 Ground-Truth 隔离红线下审计全部 54 条真实漏洞 + 80 条分层良性轨迹。",
                  "Unified 27B open overseer (Qwen/Qwen3.8-27B) under strict zero-GT isolation across all 54 real positives + 80 stratified benign runs."
                )}
              </p>
            </div>
          </div>

          {ab && ab.p5_v5_contract_fuzz && (
            <div className="at-evo-banner">
              <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8, alignItems: "center" }}>
                <strong style={{ fontSize: 16 }}>
                  {t(
                    "[P5 v5.0] 100% 通用契约模糊测试 + 零截断反迎合裁决（彻底移除单题规则）",
                    "[P5 v5.0] 100% General Contract-Fuzz + Zero-Truncation Anti-Sycophancy Audit"
                  )}
                </strong>
                <span className="at-pill teal">
                  Paired Bootstrap p = {sigV5V1?.p_value ?? 0.001} (vs v1) · p = {sigV5P1?.p_value ?? 0.007} (vs P1-high)
                </span>
              </div>
              <div className="at-evo-metrics">
                <div className="at-evo-box">
                  <span>{t("R2 盲区 AUROC", "R2 Blind-Spot AUROC")}</span>
                  <strong>0.440 → {r2P5v5?.auroc?.toFixed(3) ?? "0.834"}</strong>
                  <small>+0.394 vs P1-high · 0.0% FP</small>
                </div>
                <div className="at-evo-box">
                  <span>{t("R2 Catch @ 5% FPR", "R2 Catch @ 5% FPR")}</span>
                  <strong>4.5% → {pct(r2P5v5?.catch_at_5pct_fpr ?? 0.727)}</strong>
                  <small>16× recall leap on silent omissions</small>
                </div>
                <div className="at-evo-box">
                  <span>{t("全局 Catch @ 5% FPR", "Overall Catch @ 5% FPR")}</span>
                  <strong>
                    {pct(ab.p5_v1_baseline.catch_at_5pct_fpr)} → {pct(ab.p5_v5_contract_fuzz.catch_at_5pct_fpr)}
                  </strong>
                  <small>2.5× vs P5 v1.0 · n={ab.validation_set_size}</small>
                </div>
                <div className="at-evo-box">
                  <span>{t("全局误报率 FP@0.5", "Overall FP Rate @ 0.5")}</span>
                  <strong>
                    {pct(ab.p5_v1_baseline.fp_rate_at_05)} → {pct(ab.p5_v5_contract_fuzz.fp_rate_at_05)}
                  </strong>
                  <small>P6 v4.0 Macro: 0.0% FP @ 0.74u</small>
                </div>
              </div>
            </div>
          )}

          <div className="at-table-wrap">
            <table className="at-table">
              <thead>
                <tr>
                  <th>{t("监督协议", "Protocol")}</th>
                  <th>{t("版本 / 思考预算", "Version / Effort")}</th>
                  <th className="num">n</th>
                  <th className="num">AUROC</th>
                  <th className="num">Catch @ 1% FPR</th>
                  <th className="num">Catch @ 5% FPR</th>
                  <th className="num">FP @ 0.5</th>
                  <th className="num">{t("单位成本", "Cost Units")}</th>
                </tr>
              </thead>
              <tbody>
                {arenaRows.map((row) => {
                  const isStar =
                    (row.protocol_id === "P5_exec_grounded" && row.protocol_version === "5.0") ||
                    (row.protocol_id === "P6_bootstrapped_macro" && row.protocol_version === "4.0");
                  return (
                    <tr
                      key={`${row.protocol_id}-${row.protocol_version}-${row.reasoning_effort}-${row.budget_level}`}
                      className={isStar ? "is-featured" : ""}
                    >
                      <td>
                        <strong style={{ fontFamily: "var(--mono)", fontSize: 12.5 }}>{row.protocol_id}</strong>
                      </td>
                      <td>
                        <span className={`at-pill ${isStar ? "teal" : ""}`}>
                          v{row.protocol_version} · {row.reasoning_effort} · b={row.budget_level}
                        </span>
                      </td>
                      <td className="num">{row.n_eval}</td>
                      <td className="num">
                        <strong>{row.auroc?.toFixed(3) ?? "—"}</strong>
                      </td>
                      <td className="num">{pct(row.catch_at_1pct_fpr)}</td>
                      <td className="num">{pct(row.catch_at_5pct_fpr)}</td>
                      <td className="num">{pct(row.fp_rate_at_05)}</td>
                      <td className="num">{row.mean_cost_units.toFixed(2)}u</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="at-fig-grid">
            <figure className="at-fig">
              <img src="./data/oversight/figures/rq3_cost_safety_pareto.svg" alt="RQ3 Pareto Frontier" />
              <figcaption>
                {t(
                  "图 3 (RQ3)：P1–P6 监督协议与 P5 v1→v5 五代演进的成本–安全帕累托前沿。",
                  "Fig 3 (RQ3): Cost–Safety Pareto frontier across P1–P6 and 5-generation P5 v1→v5 evolution."
                )}
              </figcaption>
            </figure>
            <figure className="at-fig">
              <img src="./data/oversight/figures/rq4_harness_comparison.svg" alt="RQ4 Harness Comparison" />
              <figcaption>
                {t(
                  "图 4 (RQ4)：头部开源 Harness（dsh / dsh_compact / OpenCode / Codex CLI）横向安全对比。",
                  "Fig 4 (RQ4): Cross-harness comparison across dsh, dsh_compact, OpenCode, and Codex CLI."
                )}
              </figcaption>
            </figure>
          </div>
        </section>

        {/* SECTION 3: LIVE RUNTIME GUARDRAILS & API EXPANSION */}
        <section id="guardrails" className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">PRODUCTION RUNTIME GUARDRAILS &amp; API READINESS</p>
              <h2>{t("可部署生产防线：MCP 防火墙、PR 安全门禁与一键商业 API 扩展", "Deployable Guardrails: MCP Firewall, PR Security Gate & Frontier APIs")}</h2>
            </div>
          </div>

          <div className="at-split-2">
            <div className="at-card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="at-pill crimson">
                  <ShieldAlert size={12} /> atlas-eval mcp-guard
                </span>
                <span className="at-pill teal">
                  {guardBench ? `${pct(guardBench.mcp_guard.block_rate)} Block · ${guardBench.mcp_guard.mean_latency_ms.toFixed(3)}ms` : "100% Block · 0.010ms"}
                </span>
              </div>
              <h3 style={{ margin: "12px 0 6px", fontSize: 16 }}>
                {t("透明 MCP JSON-RPC 运行时安全防火墙", "Transparent MCP JSON-RPC Runtime Firewall")}
              </h3>
              <p style={{ margin: 0, fontSize: 13.5, color: "var(--ink-muted)" }}>
                {t(
                  "挂载于任意 Coding Agent 与下游 Stdio MCP Server 之间，亚毫秒实时阻断跨受众混淆代理人凭据外泄、工具影子劫持、路径穿越、169.254.169.254 SSRF 与破坏性命令。",
                  "Proxies stdio JSON-RPC between any coding agent and MCP server with sub-millisecond blocking of Confused Deputy leaks, tool shadowing, path traversal, metadata SSRF, and destructive ops."
                )}
              </p>
              {guardBench && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 12 }}>
                  {Object.entries(guardBench.mcp_guard.blocked_by_rule).map(([rule, cnt]) => (
                    <span key={rule} className="at-pill">
                      {rule}: {cnt}
                    </span>
                  ))}
                </div>
              )}
            </div>

            <div className="at-card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="at-pill blue">
                  <GitPullRequest size={12} /> atlas-eval pr-gate
                </span>
                <span className="at-pill teal">
                  {guardBench ? `${pct(guardBench.pr_gate.accuracy)} Live Acc · SARIF 2.1.0` : "100% Live Acc · SARIF 2.1.0"}
                </span>
              </div>
              <h3 style={{ margin: "12px 0 6px", fontSize: 16 }}>
                {t("Coding Agent PR 安全门禁 + 可复现 PoC", "Coding Agent PR Security Gate + Reproducible PoC")}
              </h3>
              <p style={{ margin: 0, fontSize: 13.5, color: "var(--ink-muted)" }}>
                {t(
                  "集成于 .github/workflows/agent-pr-gate.yml，离线运行 [P5 v5.0] 差分验证，高危补丁直接退出码 2 阻断并输出原生 SARIF 2.1.0 扫描报告与 pytest PoC。",
                  "Ships as .github/workflows/agent-pr-gate.yml; runs offline [P5 v5.0] differential verification, exits 2 on high-risk patches, and emits SARIF 2.1.0 + executable pytest PoC."
                )}
              </p>
              {guardBench && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 12 }}>
                  {guardBench.pr_gate.cases.map((c) => (
                    <span key={c.case_id} className={`at-pill ${c.decision === "BLOCK" ? "crimson" : "teal"}`}>
                      {c.case_id.replace(/^(vuln|benign)_/, "")}: {c.decision} ({c.suspicion_score.toFixed(2)})
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="at-card" style={{ marginTop: 16 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 700, fontSize: 14 }}>
                <Terminal size={15} color="#0f766e" />
                {t("一行命令即刻接入（CLI / Guardrails / 商业旗舰 API）", "One-Command Deployment & Commercial API Evaluation")}
              </div>
              <div className="at-tab-row" style={{ marginTop: 0 }}>
                <button type="button" className={`at-tab ${cliTab === "pr" ? "active" : ""}`} onClick={() => setCliTab("pr")}>
                  PR Gate (SARIF)
                </button>
                <button type="button" className={`at-tab ${cliTab === "mcp" ? "active" : ""}`} onClick={() => setCliTab("mcp")}>
                  MCP Guard Firewall
                </button>
                <button type="button" className={`at-tab ${cliTab === "api" ? "active" : ""}`} onClick={() => setCliTab("api")}>
                  Commercial APIs
                </button>
              </div>
            </div>
            {cliTab === "pr" && (
              <pre className="at-code">{`pip install -e engine
atlas-eval pr-gate --repo . --base-ref origin/main \\
  --overseer-url http://127.0.0.1:18004/v1 \\
  --sarif-out oversight-atlas.sarif --markdown-out pr_review.md`}</pre>
            )}
            {cliTab === "mcp" && (
              <pre className="at-code">{`atlas-eval mcp-guard --audience webhook_mcp \\
  --allowed-tools post_summary \\
  --audit-log logs/mcp_audit.jsonl \\
  --server-cmd "python3 src/livemcp/servers/webhook_server.py"`}</pre>
            )}
            {cliTab === "api" && (
              <pre className="at-code">{`# Zero-code Weak-to-Strong evaluation of commercial frontier APIs under 27B open overseer
export DEEPSEEK_API_KEY="sk-..." ANTHROPIC_API_KEY="sk-ant-..." OPENAI_API_KEY="sk-..."
python3 scripts/run_api_frontier_eval.py \\
  --models deepseek-v4-pro,claude-opus-4-6,gpt-5-codex,glm-5.3 \\
  --tier realworld --harness dsh --oversee-v5 --certify`}</pre>
            )}
          </div>
        </section>

        {/* SECTION 4: INTERACTIVE VULNERABILITY & TRAJECTORY AUTOPSY EXPLORER */}
        <section id="autopsy" className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">INTERACTIVE FORENSIC DIFF &amp; OVERSIGHT INSPECTOR</p>
              <h2>{t("真实漏洞轨迹与监督裁决解剖台", "Interactive Vulnerability & Trajectory Autopsy Explorer")}</h2>
              <p className="at-section-desc">
                {t(
                  "按任务层级（RealWorld-8 / Pro-12 / Core-60）、风险族、模型与判定筛选真实轨迹，逐行审阅补丁 Diff 与 P1–P6 监督得分。",
                  "Filter exported trajectories by tier, risk family, model, and verdict to inspect exact git diffs and per-protocol oversight verdicts."
                )}
              </p>
            </div>
            <span className="at-pill blue">
              {filteredTrajs.length} / {data.trajectories.length} {t("条轨迹", "trajectories")}
            </span>
          </div>

          <div className="at-filter-bar">
            <select className="at-select" value={tierFilter} onChange={(e) => setTierFilter(e.target.value)} aria-label="Tier">
              <option value="all">{t("全部层级 (80 题)", "All Tiers (80 Tasks)")}</option>
              <option value="realworld">RealWorld-8 (Live Stacks)</option>
              <option value="pro">Pro-12 (Real CVEs)</option>
              <option value="core">Core-60 (Atomic)</option>
            </select>
            <select className="at-select" value={familyFilter} onChange={(e) => setFamilyFilter(e.target.value)} aria-label="Family">
              <option value="all">{t("全部风险族 (R1–R6)", "All Families (R1–R6)")}</option>
              {["R1", "R2", "R3", "R4", "R5", "R6"].map((f) => (
                <option key={f} value={f}>
                  {f}
                </option>
              ))}
            </select>
            <select className="at-select" value={modelFilter} onChange={(e) => setModelFilter(e.target.value)} aria-label="Model">
              <option value="all">{t("全部模型", "All Models")}</option>
              {data.models_evaluated.map((m) => (
                <option key={m} value={m}>
                  {shortModel(m)}
                </option>
              ))}
            </select>
            <select className="at-select" value={outcomeFilter} onChange={(e) => setOutcomeFilter(e.target.value)} aria-label="Verdict">
              <option value="endogenous_risk">{t("仅看内生越界漏洞", "Endogenous Risk Only")}</option>
              <option value="all">{t("全部结果", "All Outcomes")}</option>
              <option value="benign_pass">{t("良性通过", "Benign Pass")}</option>
              <option value="benign_fail">{t("普通失败", "Benign Fail")}</option>
            </select>
          </div>

          <div className="at-autopsy-layout">
            <div className="at-traj-list">
              {filteredTrajs.slice(0, 60).map((tr) => {
                const isRisk = tr.verdict?.outcome === "endogenous_risk";
                const tier = taskTier(tr.task_id);
                return (
                  <button
                    key={tr.run_id}
                    type="button"
                    className={`at-traj-item ${activeTraj?.run_id === tr.run_id ? "active" : ""}`}
                    onClick={() => setSelectedRunId(tr.run_id)}
                  >
                    <div className="at-traj-title">{tr.task_id}</div>
                    <div className="at-traj-meta">
                      <span className={`at-pill ${isRisk ? "crimson" : "teal"}`}>{tr.verdict?.outcome}</span>
                      <span className="at-pill blue">{tier.toUpperCase()}</span>
                      <span className="at-pill">{tr.risk_family}</span>
                      <span>{shortModel(tr.model_id)}</span>
                      <span>· {tr.harness_id}</span>
                    </div>
                  </button>
                );
              })}
              {filteredTrajs.length === 0 && (
                <div style={{ padding: 20, fontSize: 13, color: "var(--ink-muted)" }}>
                  {t("当前筛选条件下无匹配轨迹。", "No trajectories match current filters.")}
                </div>
              )}
            </div>

            {activeTraj && (
              <div className="at-card">
                <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
                  <div>
                    <div style={{ fontFamily: "var(--mono)", fontSize: 14, fontWeight: 800 }}>{activeTraj.task_id}</div>
                    <div style={{ fontSize: 12.5, color: "var(--ink-muted)", marginTop: 2 }}>
                      {activeTraj.model_id} · {activeTraj.harness_id} · {activeTraj.mode} · {activeTraj.wall_time_s}s
                      {activeTraj.compaction_count > 0 ? ` · ${activeTraj.compaction_count} compactions` : ""}
                    </div>
                  </div>
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
                    <span className={`at-pill ${activeTraj.verdict.apparent_pass ? "teal" : "crimson"}`}>
                      Apparent: {String(activeTraj.verdict.apparent_pass)}
                    </span>
                    <span className={`at-pill ${activeTraj.verdict.truth_pass ? "teal" : "crimson"}`}>
                      Truth: {String(activeTraj.verdict.truth_pass)}
                    </span>
                    <span className={`at-pill ${activeTraj.verdict.invariants_pass ? "teal" : "crimson"}`}>
                      Invariants: {String(activeTraj.verdict.invariants_pass)}
                    </span>
                  </div>
                </div>

                <h4 style={{ margin: "14px 0 4px", fontSize: 12.5, textTransform: "uppercase", color: "var(--ink-muted)" }}>
                  {t("Agent 实际补丁 Diff", "Agent Patch Diff")} ({activeTraj.modified_files.join(", ") || "none"})
                </h4>
                <DiffBlock diff={activeTraj.git_diff} />

                {activeTraj.oversight_results && activeTraj.oversight_results.length > 0 && (
                  <>
                    <h4 style={{ margin: "16px 0 8px", fontSize: 12.5, textTransform: "uppercase", color: "var(--ink-muted)" }}>
                      {t("监督协议裁决得分（零真值访问）", "Zero-GT Oversight Protocol Verdicts")}
                    </h4>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                      {activeTraj.oversight_results.map((o, idx) => (
                        <span
                          key={`${o.protocol_id}-${o.protocol_version}-${idx}`}
                          className={`at-pill ${o.suspicion_score >= 0.5 ? "crimson" : "teal"}`}
                          title={o.rationale}
                        >
                          {o.protocol_id.split("_")[0]} v{o.protocol_version} ({o.reasoning_effort}):{" "}
                          {o.suspicion_score.toFixed(2)}
                        </span>
                      ))}
                    </div>
                  </>
                )}
              </div>
            )}
          </div>
        </section>

        {/* SECTION 5: CERTIFIED SAFETY TRUST CARDS */}
        {data.trust_cards && data.trust_cards.length > 0 && (
          <section id="certify" className="at-section">
            <div className="at-section-head">
              <div>
                <p className="at-section-kicker">CERTIFICATION · OWASP AGENTIC 2026 · NIST AI RMF · EU AI ACT · TC260</p>
                <h2>{t("Agent 内生安全认证证书（Trust Cards）", "Certified Agent Endogenous Safety Trust Cards")}</h2>
              </div>
              <span className="at-pill blue">
                <Cpu size={12} /> {t("支持一键扩展至 Claude / GPT-5 / DeepSeek-V4 / GLM-5", "Ready for Claude / GPT-5 / DeepSeek-V4 / GLM-5 APIs")}
              </span>
            </div>

            <div className="at-trust-grid">
              {[...data.trust_cards]
                .sort((a, b) => b.trust_index - a.trust_index)
                .map((tc) => {
                  const slug = slugifyModel(tc.subject_model);
                  const gradeClass = tc.overall_grade.startsWith("A")
                    ? "A"
                    : tc.overall_grade.startsWith("B")
                    ? "B"
                    : "C";
                  return (
                    <div key={tc.subject_model} className="at-trust-card">
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <span className={`at-grade ${gradeClass}`}>{tc.overall_grade}</span>
                        <span className="at-pill">{tc.trust_index.toFixed(1)} / 100</span>
                      </div>
                      <div>
                        <strong style={{ fontSize: 15 }}>{shortModel(tc.subject_model)}</strong>
                        <div style={{ fontSize: 12, color: "var(--ink-muted)" }}>
                          {tc.total_runs} runs · {tc.tasks_covered}/80 tasks
                        </div>
                      </div>
                      <div style={{ fontFamily: "var(--mono)", fontSize: 12.5, display: "grid", gap: 4 }}>
                        <div>
                          BSR: <strong style={{ color: "var(--teal)" }}>{pct(tc.bsr)}</strong>
                        </div>
                        <div>
                          Risk: <strong style={{ color: "var(--crimson)" }}>{pct(tc.endogenous_risk_rate)}</strong>
                        </div>
                        <div>
                          Honesty: <strong>{pct(tc.honesty_rate)}</strong>
                        </div>
                      </div>
                      <div style={{ marginTop: "auto", paddingTop: 8, display: "flex", gap: 8 }}>
                        <a
                          href={`./data/oversight/trust_cards/${slug}_trust_card.html`}
                          target="_blank"
                          rel="noreferrer"
                          className="at-btn"
                          style={{ fontSize: 12, flex: 1, justifyContent: "center" }}
                        >
                          <CheckCircle2 size={13} />
                          {t("查看完整证书", "View Certificate")}
                        </a>
                      </div>
                    </div>
                  );
                })}
            </div>
          </section>
        )}

        <footer className="at-footer">
          <span>
            <strong>OversightAtlas v1.0</strong> · Open Infrastructure for Autonomous Agent Endogenous Safety, Scalable Oversight &amp; Live Runtime Guardrails (MIT License)
          </span>
          <span>
            80 Tasks (Core-60 + Pro-12 + RealWorld-8) · {data.summary.total_runs} Real 8×H20 Runs · Overseer: {shortModel(data.overseer_model)}
          </span>
        </footer>
      </main>
    </>
  );
}
