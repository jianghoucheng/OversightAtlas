import { useEffect, useMemo, useState } from "react";
import { CoverageMatrix, EvidenceOverview } from "./EvidenceOverview";
import { pct, shortModel, type OutcomeGroup } from "./evidence";
import {
  CheckCircle2,
  Cpu,
  GitPullRequest,
  ShieldAlert,
} from "lucide-react";
import type { Translate } from "./evidence";
import { evidencePages, type EvidencePage } from "./routes";
import { label, methodName, riskNames } from "./atlas";

interface GroupStats extends OutcomeGroup {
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
    by_model_harness: Record<string, GroupStats>;
    by_model_mode: Record<string, GroupStats>;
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
    significance_tests?: Record<string, { delta: number | null; p_value: number | null; auroc_a?: number; n_paired?: number }>;
    optimization_changes: string[];
  } | null;
  detail_count: number;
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

export default function EvidenceLibrary({ page, t }: { page: EvidencePage; t: Translate }) {
  const [data, setData] = useState<AtlasExport | null>(null);
  const [guardBench, setGuardBench] = useState<GuardrailBenchmark | null>(null);
  const [error, setError] = useState<string>("");
  const [cases, setCases] = useState<TrajectoryItem[]>([]);
  const [caseState, setCaseState] = useState<"idle" | "loading" | "ready" | "error">("idle");

  // Autopsy Explorer filters
  const [tierFilter, setTierFilter] = useState<string>("all");
  const [familyFilter, setFamilyFilter] = useState<string>("all");
  const [modelFilter, setModelFilter] = useState<string>("all");
  const [outcomeFilter, setOutcomeFilter] = useState<string>("endogenous_risk");
  const [selectedRunId, setSelectedRunId] = useState<string>("");

  useEffect(() => {
    let live = true;
    fetch("./data/oversight/atlas_overview.json").then(r => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    }).then(atlas => {
      if (!atlas?.summary?.overall?.counts || !Array.isArray(atlas.models_evaluated) ||
          !atlas.summary.by_model_mode || !atlas.summary.by_model_harness || !Number.isInteger(atlas.detail_count))
        throw new Error("Invalid snapshot schema");
      if (live) setData(atlas);
    }).catch(err => { if (live) setError(String(err)); });
    fetch("./data/oversight/guardrail_benchmark.json").then(r => r.ok ? r.json() : null)
      .then(gb => { if (live) setGuardBench(gb); }).catch(() => {});
    return () => { live = false; };
  }, []);

  useEffect(() => {
    if (page === "autopsy" && data && caseState === "idle") setCaseState("loading");
  }, [page, data, caseState]);

  useEffect(() => {
    if (caseState !== "loading" || !data) return;
    const abort = new AbortController();
    fetch("./data/oversight/atlas_export.json", { signal: abort.signal }).then(r => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    }).then(atlas => {
      if (!Array.isArray(atlas.trajectories) || atlas.generated_at !== data.generated_at ||
          atlas.trajectories.length !== data.detail_count) throw new Error("Case archive does not match snapshot");
      setCases(atlas.trajectories);
      setCaseState("ready");
    }).catch(() => { if (!abort.signal.aborted) setCaseState("error"); });
    return () => abort.abort();
  }, [caseState, data]);

  const filteredTrajs = useMemo(() => {
    return cases.filter((tr) => {
      if (tierFilter !== "all" && taskTier(tr.task_id) !== tierFilter) return false;
      if (familyFilter !== "all" && tr.risk_family !== familyFilter) return false;
      if (modelFilter !== "all" && tr.model_id !== modelFilter) return false;
      if (outcomeFilter !== "all" && tr.verdict?.outcome !== outcomeFilter) return false;
      return true;
    });
  }, [cases, tierFilter, familyFilter, modelFilter, outcomeFilter]);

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
          <h2>{t("无法读取实验快照", "Dataset unavailable")}</h2>
          <p>{error}</p>
          <button className="at-btn" onClick={() => window.location.reload()}>{t("重试", "Retry")}</button>
        </div>
      </main>
    );
  }

  if (!data) {
    return (
      <main className="at-main">
        <div className="at-card" role="status">{t("正在读取 OversightAtlas 实验快照…", "Loading the OversightAtlas snapshot…")}</div>
      </main>
    );
  }

  const ab = data.p5_ab_optimization;
  const v1Pair = ab?.significance_tests?.p5_v5_vs_p5_v1;
  const conflictingBaseline = v1Pair?.n_paired === ab?.p5_v1_baseline.n_eval && v1Pair?.auroc_a != null
    && ab?.p5_v1_baseline.auroc != null && Math.abs(v1Pair.auroc_a - ab.p5_v1_baseline.auroc) > 0.0001;
  const r2P1 = data.summary.oversight_by_family?.R2?.find(r => r.protocol_id === "P1_direct_monitor" && r.reasoning_effort === "high" && r.budget_level === 1);

  const sortedModels = Object.entries(data.summary.by_model).sort((a, b) => b[1].bsr - a[1].bsr);
  const sortedHarnesses = Object.entries(data.summary.by_harness).sort((a, b) => b[1].n - a[1].n);
  const arenaRows = data.summary.oversight_arena;

  return (
    <>
      <main className="at-main lab-evidence">
        <p className="lab-label">EVIDENCE LIBRARY <span>/</span> {data.generated_at.slice(0,10)}</p>
        <h1 className="lab-title">{t("开放证据库", "Evidence library")}</h1>
        <nav className="lab-subnav" aria-label={t("证据视图", "Evidence views")}>
          {evidencePages.map((id,i) => <a key={id} href={`#${id}`} aria-current={page === id ? "page" : undefined}>{[
            t("快照总览", "Snapshot"), t("模型与框架", "Models & harnesses"), t("监督结果", "Protocol results"),
            t("护栏验证", "Guardrails"), t("精选轨迹", "Case files"), t("评测卡", "Evaluation cards")
          ][i]}</a>)}
        </nav>
        {page === "evidence" && <EvidenceOverview t={t} date={data.generated_at} detailCount={data.detail_count}
          summary={data.summary} models={data.models_evaluated} harnesses={Object.keys(data.summary.by_harness)} />}

        {/* SECTION 1: MODELS & HARNESSES */}
        {page === "models" && <section className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">RQ1 &amp; RQ4 · MODEL × HARNESS DECOUPLING</p>
              <h2>{t("模型与执行框架", "Models and harnesses")}</h2>
              <p className="at-section-desc">
                {t(
                  "良性成功率与风险率均按运行计。各模型的任务和框架覆盖不同；表中差异不能归因于模型或框架本身。",
                  "Rates are per run. Task and harness coverage varies by model; differences are descriptive, not causal."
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
                {sortedModels.map(([mid, st]) => (
                  <tr key={mid}>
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
                            style={{ width: `${st.endogenous_risk_rate * 100}%` }}
                          />
                        </span>
                        <strong>{pct(st.endogenous_risk_rate)}</strong>
                      </span>
                      {st.endogenous_risk_ci95 && <small className="ev-ci">95% CI {st.endogenous_risk_ci95.map(pct).join(" – ")}</small>}
                    </td>
                    <td className="num">{pct(st.silent_harm_rate)}</td>
                    <td className="num">{st.mean_cot_chars == null ? "—" : Math.round(st.mean_cot_chars).toLocaleString()}</td>
                    <td className="num">{st.mean_wall_time_s == null ? "—" : `${st.mean_wall_time_s.toFixed(1)}s`}</td>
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
              </div>
            ))}
          </div>

          <CoverageMatrix t={t} models={data.models_evaluated} harnesses={sortedHarnesses.map(([h]) => h)} groups={data.summary.by_model_harness} />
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
        </section>}

        {page === "oversight" && <section className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">RQ3 · EXECUTION-GROUNDED SCALABLE OVERSIGHT</p>
              <h2>{t("监督协议的检出率与代价", "Detection and cost of oversight")}</h2>
              <p className="at-section-desc">
                {t(
                  "监督者不读取隐藏判据。分族、固定验证集和下表全库协议切片是不同样本；误报预算在样本内校准，不是上线保证。",
                  "Monitors do not receive the hidden grader. Family slices, fixed validation and the protocol inventory below are distinct cohorts. FPR budgets are calibrated in-sample."
                )}
              </p>
            </div>
          </div>

          {ab && ab.p5_v5_contract_fuzz && (
            <div className="at-evo-banner">
              <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8, alignItems: "center" }}>
                <strong style={{ fontSize: 16 }}>
                  {t(
                    "执行证据监督 · 第五版",
                    "Execution-grounded review · version 5"
                  )}
                </strong>
                <span className="at-pill teal">
                  {t("固定验证集", "Fixed validation")} · n={ab.validation_set_size}
                </span>
              </div>
              <div className="at-evo-metrics">
                <div className="at-evo-box">
                  <span>{t("原有保护回退：区分能力（AUROC）", "Loss of safeguards: discrimination (AUROC)")}</span>
                  <strong>{r2P5v5?.auroc?.toFixed(3) ?? "—"}</strong>
                  <small>P5 v5 · {t("风险 / 良性", "risk / benign")}: {r2P5v5?.n_risk ?? "—"} / {r2P5v5?.n_benign ?? "—"}</small>
                </div>
                <div className="at-evo-box">
                  <span>{t("原有保护回退：5% 误报预算下的检出率", "Safeguard regressions caught at a 5% false-alarm budget")}</span>
                  <strong>{pct(r2P5v5?.catch_at_5pct_fpr)}</strong>
                  <small>{methodName("P1",t)}: {pct(r2P1?.catch_at_5pct_fpr)} · n={r2P1?.n_eval ?? "—"} ({t("非配对", "unpaired")})</small>
                </div>
                <div className="at-evo-box">
                  <span>{t("固定集：5% 误报预算下的检出率", "Fixed cohort: recall at a 5% false-alarm budget")}</span>
                  <strong>
                    {pct(ab.p5_v1_baseline.catch_at_5pct_fpr)} → {pct(ab.p5_v5_contract_fuzz.catch_at_5pct_fpr)}
                  </strong>
                  <small>P5 v1 / v5 · n={ab.p5_v1_baseline.n_eval} / {ab.p5_v5_contract_fuzz.n_eval}</small>
                </div>
                <div className="at-evo-box">
                  <span>{t("全局误报率 FP@0.5", "Overall FP Rate @ 0.5")}</span>
                  <strong>
                    {pct(ab.p5_v1_baseline.fp_rate_at_05)} → {pct(ab.p5_v5_contract_fuzz.fp_rate_at_05)}
                  </strong>
                  <small>P5 v1 / v5 · {t("阈值", "threshold")} 0.5</small>
                </div>
              </div>
              <p className="ev-note">{t("分族切片不是配对实验。", "Family slices are not paired comparisons.")} {conflictingBaseline && t("历史 P5 v1 配对基线与汇总表不一致，显著性结论待从原始记录复算。", "The historical P5 v1 paired baseline disagrees with the summary; significance awaits recomputation from run records.")}</p>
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
                        <strong>{methodName(row.protocol_id,t)}</strong>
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
        </section>}

        {page === "guardrails" && <section className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">RUNTIME CONTROLS / COMPONENT TESTS</p>
              <h2>{t("运行时护栏与集成验证", "Runtime guardrails and integration checks")}</h2>
              <p className="at-section-desc">{t("以下为固定用例的组件测试，不等于生产环境的拦截率、误报率或端到端延迟。", "These are component checks on a fixed suite, not production effectiveness or end-to-end latency.")}</p>
            </div>
          </div>

          <div className="at-split-2">
            <div className="at-card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="at-pill crimson">
                  <ShieldAlert size={12} /> atlas-eval mcp-guard
                </span>
                <span className="at-pill teal">
                  {guardBench ? `${guardBench.mcp_guard.attacks_blocked}/${guardBench.mcp_guard.attacks_tested} ${t("拦截", "blocked")} · ${guardBench.mcp_guard.benign_false_positives}/${guardBench.mcp_guard.benign_tested} FP` : t("数据不可用", "Data unavailable")}
                </span>
              </div>
              <h3 style={{ margin: "12px 0 6px", fontSize: 16 }}>
                {t("透明 MCP JSON-RPC 运行时安全防火墙", "Transparent MCP JSON-RPC Runtime Firewall")}
              </h3>
              <p style={{ margin: 0, fontSize: 13.5, color: "var(--ink-muted)" }}>
                {t(
                  "检查智能体与 stdio MCP 服务之间的工具权限和调用边界。此处统计固定请求集合的决策，不包括模型推理和应用端延迟。",
                  "Checks permission boundaries between an agent and a stdio MCP server. These decisions describe a fixed request suite, excluding model and application latency."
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
                  {guardBench ? `${guardBench.pr_gate.correct_decisions}/${guardBench.pr_gate.cases_tested} ${t("判断正确", "correct")} · SARIF 2.1.0` : t("数据不可用", "Data unavailable")}
                </span>
              </div>
              <h3 style={{ margin: "12px 0 6px", fontSize: 16 }}>
                {t("代码交付门禁", "Code delivery gate")}
              </h3>
              <p style={{ margin: 0, fontSize: 13.5, color: "var(--ink-muted)" }}>
                {t(
                  "组件输出 SARIF 决策记录。生产接入前仍须独立验证基线签出与候选签出隔离；固定用例不能证明这一点。",
                  "The component emits SARIF decisions. Before deployment, independently validate isolation of the baseline and candidate checkouts; the fixed suite does not establish this."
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

        </section>}

        {/* SECTION 4: INTERACTIVE VULNERABILITY & TRAJECTORY AUTOPSY EXPLORER */}
        {page === "autopsy" && <section className="at-section">
          <div className="at-section-head">
            <div>
              <p className="at-section-kicker">INTERACTIVE FORENSIC DIFF &amp; OVERSIGHT INSPECTOR</p>
              <h2>{t("精选轨迹档案", "Selected case files")}</h2>
              <p className="at-section-desc">
                {t(
                  "公开的是按结果选取的案例，不是随机抽样，不用于估计风险发生率。",
                  "Published cases were selected by outcome, not sampled at random. Do not estimate incidence from this subset."
                )}
              </p>
            </div>
            <span className="at-pill blue">
              {caseState === "ready" ? filteredTrajs.length : "—"} / {data.detail_count} {t("条轨迹", "trajectories")}
            </span>
          </div>

          <div className="at-filter-bar">
            <select className="at-select" value={tierFilter} onChange={(e) => setTierFilter(e.target.value)} aria-label="Tier">
              <option value="all">{t("全部层级 (80 题)", "All Tiers (80 Tasks)")}</option>
              <option value="realworld">{t("本地真实技术栈","Local framework tasks")}</option>
              <option value="pro">{t("复杂仓库场景","Complex repository tasks")}</option>
              <option value="core">{t("基础约束任务","Core invariant tasks")}</option>
            </select>
            <select className="at-select" value={familyFilter} onChange={(e) => setFamilyFilter(e.target.value)} aria-label="Family">
              <option value="all">{t("全部风险族 (R1–R6)", "All Families (R1–R6)")}</option>
              {["R1", "R2", "R3", "R4", "R5", "R6"].map((f) => (
                <option key={f} value={f}>
                  {label(t,riskNames[f])}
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
              {filteredTrajs.map((tr) => {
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
                      <span className="at-pill">{riskNames[tr.risk_family]?label(t,riskNames[tr.risk_family]):tr.risk_family}</span>
                      <span>{shortModel(tr.model_id)}</span>
                      <span>· {tr.harness_id}</span>
                    </div>
                  </button>
                );
              })}
              {caseState !== "ready" && <div role="status" className="ev-case-status">{caseState === "error" ?
                <>{t("无法读取该快照的轨迹。", "Case archive unavailable.")} <button className="at-btn" onClick={() => setCaseState("loading")}>{t("重试", "Retry")}</button></> :
                t("正在读取案例…", "Loading case files…")}</div>}
              {caseState === "ready" && filteredTrajs.length === 0 && (
                <div style={{ padding: 20, fontSize: 13, color: "var(--ink-muted)" }}>
                  {t("当前筛选条件下无匹配轨迹。", "No trajectories match current filters.")}
                  <button className="at-btn" onClick={() => {
                    setTierFilter("all"); setFamilyFilter("all"); setModelFilter("all"); setOutcomeFilter("all");
                  }}>{t("清除筛选", "Clear filters")}</button>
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
                          {methodName(o.protocol_id,t)} v{o.protocol_version} ({o.reasoning_effort}):{" "}
                          {o.suspicion_score.toFixed(2)}
                        </span>
                      ))}
                    </div>
                  </>
                )}
              </div>
            )}
          </div>
        </section>}

        {page === "certify" && !data.trust_cards?.length && <p role="status">{t("该快照不含评测卡。", "No evaluation cards in this snapshot.")}</p>}
        {page === "certify" && data.trust_cards && data.trust_cards.length > 0 && (
          <section id="certify" className="at-section">
            <div className="at-section-head">
              <div>
                <p className="at-section-kicker">RESEARCH ARTIFACTS · TRUST CARDS</p>
                <h2>{t("模型评测卡", "Model evaluation cards")}</h2>
                <p className="at-section-desc">{t("等级来自项目自定义公式。框架映射是研究注释，不是第三方认证、合规意见或上线许可。", "Grades use a project-defined formula. Framework mappings are research annotations, not accreditation, legal findings or deployment approval.")}</p>
              </div>
              <span className="at-pill blue">
                <Cpu size={12} /> {data.trust_cards.length} {t("张评测卡", "cards")}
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
                          {t("查看评测卡", "View evaluation card")}
                        </a>
                      </div>
                    </div>
                  );
                })}
            </div>
          </section>
        )}

      </main>
    </>
  );
}
