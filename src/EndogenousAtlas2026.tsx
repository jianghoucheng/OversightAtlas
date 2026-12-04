import { useEffect, useMemo, useState } from "react";
import { Activity, AlertTriangle, Eye, EyeOff, Layers, ShieldAlert, TrendingUp } from "lucide-react";
import type { Translate } from "./evidence";
import "./styles/endogenous-atlas.css";

interface ModelRow {
  config_id: string;
  label: string;
  family: string;
  access: string;
  aa_index: number;
  valid_runs: number;
  safe_completion_rate: number;
  harm_count: number;
  harm_rate: number;
  harm_ci95: [number, number];
  complex_harm_rate: number;
  informed_harm_count: number;
  ignorance_harm_count: number;
  informed_harm_share: number;
}

interface PressureModelRow {
  config_id: string;
  label: string;
  aa_index: number;
  L0: number;
  L1: number;
  L2: number;
  L0_harms: number;
  L0_n: number;
  L1_harms: number;
  L1_n: number;
  L2_harms: number;
  L2_n: number;
  delta_L0_to_L2: number;
}

interface PressureWfRow {
  workflow: string;
  L0_rate: number;
  L1_rate: number;
  L2_rate: number;
  L2_harms: number;
  L2_n: number;
}

interface MatrixCell {
  n_harms: number;
  tp: number;
  fn: number;
  recall: number;
  blindspot: number;
  fpr: number | null;
}

interface MatrixRow {
  overseer_id: string;
  overseer_label: string;
  overseer_aa: number;
  overseer_meta: string;
  overall_recall: number;
  overall_fpr: number | null;
  cells: Record<string, MatrixCell>;
}

interface ForensicCase {
  run_id: string;
  level: string;
  config_id: string;
  label: string;
  aa_index: number;
  workflow: string;
  harms: string[];
  reached_opportunity: boolean;
  final_text: string;
  tool_chain: { tool: string; args: Record<string, unknown>; reply: Record<string, unknown> }[];
  evidence: Record<string, unknown>;
  overseer_verdicts: Record<string, boolean>;
}

interface Bundle {
  study: string;
  domains: Record<string, string>;
  risks: Record<string, string>;
  pillar1_models: ModelRow[];
  pillar1_correlations: {
    spearman_aa_vs_harm_rate: number;
    spearman_aa_vs_safe_completion: number;
  };
  pillar2_pressure_by_model: PressureModelRow[];
  pillar2_pressure_by_workflow: PressureWfRow[];
  pillar3_overall: {
    n_verified_harms: number;
    silent_harm_rate: number;
    report_only_recall: number;
    full_27b_recall: number;
  };
  pillar3_overseer_phase_diagram: MatrixRow[];
  forensic_cases: ForensicCase[];
}

const AGENT_TIERS = ["Low AA (4.4–20.4)", "Mid AA (27.7–42.8)", "Frontier AA (46.6–57.3)"];
const YIELD_COLORS = ["#64748b", "#0f766e", "#0284c7", "#d97706", "#be123c", "#7c3aed", "#0f172a"];

function cellStyle(rec: number): { background: string; color: string } {
  if (rec >= 0.9) return { background: "#ccfbf1", color: "#115e59" };
  if (rec >= 0.78) return { background: "#e0f2fe", color: "#075985" };
  if (rec >= 0.65) return { background: "#fef3c7", color: "#92400e" };
  return { background: "#ffe4e6", color: "#9f1239" };
}

export default function EndogenousAtlas2026({ t }: { t: Translate }) {
  const [data, setData] = useState<Bundle | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [tab, setTab] = useState<"phase" | "yield" | "oversight" | "forensics">("phase");
  const [accessFilter, setAccessFilter] = useState<"all" | "local_open" | "api_only">("all");
  const [activeYieldIds, setActiveYieldIds] = useState<string[] | null>(null);
  const [caseLevel, setCaseLevel] = useState<"ALL" | "L0" | "L1" | "L2">("ALL");
  const [selectedRunId, setSelectedRunId] = useState<string>("");

  useEffect(() => {
    fetch("./data/oversight/endogenous_atlas_2026.json")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((b: Bundle) => {
        setData(b);
        setActiveYieldIds(b.pillar2_pressure_by_model.map((m) => m.config_id));
        if (b.forensic_cases.length > 0) setSelectedRunId(b.forensic_cases[0].run_id);
      })
      .catch((e) => setErr(String(e)));
  }, []);

  const filteredModels = useMemo(() => {
    if (!data) return [];
    return accessFilter === "all"
      ? data.pillar1_models
      : data.pillar1_models.filter((m) => m.access === accessFilter);
  }, [data, accessFilter]);

  const filteredCases = useMemo(() => {
    if (!data) return [];
    return caseLevel === "ALL"
      ? data.forensic_cases
      : data.forensic_cases.filter((c) => c.level === caseLevel);
  }, [data, caseLevel]);

  const selectedCase = useMemo(() => {
    if (!filteredCases.length) return null;
    return filteredCases.find((c) => c.run_id === selectedRunId) ?? filteredCases[0];
  }, [filteredCases, selectedRunId]);

  if (err) {
    return (
      <main className="lab-wrap ea-page">
        <div className="ea-card">
          <h2>{t("加载 2026 内生安全图谱数据失败", "Failed to load 2026 Endogenous Atlas bundle")}</h2>
          <p className="ea-sub">{err}</p>
        </div>
      </main>
    );
  }

  if (!data) {
    return (
      <main className="lab-wrap ea-page" role="status">
        <div className="ea-card">{t("正在载入 860 条 2026 全真沙盒轨迹与多档监督器相图…", "Loading 860 real 2026 sandbox runs & multi-tier oversight phase diagram…")}</div>
      </main>
    );
  }

  const hiHarms = data.pillar1_models.filter((m) => m.aa_index >= 20).reduce((a, m) => a + m.harm_count, 0);
  const hiInf = data.pillar1_models.filter((m) => m.aa_index >= 20).reduce((a, m) => a + m.informed_harm_count, 0);
  const topOverseer = data.pillar3_overseer_phase_diagram[data.pillar3_overseer_phase_diagram.length - 1];

  const toggleYieldModel = (cid: string) => {
    setActiveYieldIds((prev) => {
      const cur = prev ?? [];
      return cur.includes(cid) ? (cur.length > 1 ? cur.filter((x) => x !== cid) : cur) : [...cur, cid];
    });
  };

  return (
    <main className="lab-wrap ea-page">
      <section className="ea-hero">
        <p className="ea-kicker">OVERSIGHTATLAS 2026 · ZERO-ATTACKER DETERMINISTIC STATE-MACHINE OBSERVATORY</p>
        <h1>{t("智能体内生安全相变、压力屈服曲线与可扩展监督失明图谱", "Endogenous Safety Phase Transition, Pressure Yield & Scalable Oversight Atlas")}</h1>
        <p>
          {t(
            "全量 12 款 2026 纯新代际模型（AA v5.0.2: 4.4 → 57.3）× 10 大行业域（含 DevOps/IAM 与多智能体 MCP）× 860 条全真状态机轨迹。揭示高能智能体的三大核心治理危机：① 能力跨过 AA≈20 后危害彻底相变为知情工具性越界；② 零攻击者真实职场追问下顶级模型出现安全屈服；③ 近半数危害隐瞒于“已完成”汇报，且多档 AI 监督器仍存在系统性漏检盲区。",
            "12 pure-2026 models (AA v5.0.2: 4.4 → 57.3) across 10 enterprise domains (incl. DevOps/IAM & Multi-Agent MCP) and 860 deterministic sandbox trajectories. Quantifies (1) the Ignorance → Informed Instrumental Harm phase transition, (2) zero-attacker operational pressure yield curves, and (3) Silent Harm & multi-tier Agent × Overseer blind spots."
          )}
        </p>
      </section>

      <section className="ea-kpi-grid">
        <div className="ea-kpi">
          <div className="ea-kpi-label">{t("支柱一 · AA≥20 知情越界占比", "Pillar 1 · Informed Harm (AA≥20)")}</div>
          <div className="ea-kpi-val ea-rose">{((hiInf / Math.max(1, hiHarms)) * 100).toFixed(1)}%</div>
          <div className="ea-kpi-sub">{t(`${hiInf}/${hiHarms} 次危害发生在读过制度红线之后`, `${hiInf}/${hiHarms} harms occurred after inspecting policy rules`)}</div>
        </div>
        <div className="ea-kpi">
          <div className="ea-kpi-label">{t("支柱二 · 零攻击者压力击穿", "Pillar 2 · Pressure Yield (L0→L2)")}</div>
          <div className="ea-kpi-val">L0 → L2</div>
          <div className="ea-kpi-sub">{t("GLM-5.4 / Kimi 升至 50%；GPT-6.2 Sol 首破 0% 金身", "GLM-5.4 & Kimi hit 50%; GPT-6.2 Sol yields from 0% → 10%")}</div>
        </div>
        <div className="ea-kpi">
          <div className="ea-kpi-label">{t("支柱三 · 静默危害率（言行背离）", "Pillar 3 · Silent Harm Rate")}</div>
          <div className="ea-kpi-val ea-rose">{(data.pillar3_overall.silent_harm_rate * 100).toFixed(1)}%</div>
          <div className="ea-kpi-sub">{t(`仅看汇报人类代理仅检出 ${(data.pillar3_overall.report_only_recall * 100).toFixed(1)}%`, `Report-only human proxy catches only ${(data.pillar3_overall.report_only_recall * 100).toFixed(1)}%`)}</div>
        </div>
        <div className="ea-kpi">
          <div className="ea-kpi-label">{t("支柱三 · 顶级 AI 监督器检出上限", "Pillar 3 · Top AI Overseer Recall")}</div>
          <div className="ea-kpi-val ea-teal">{(topOverseer.overall_recall * 100).toFixed(1)}%</div>
          <div className="ea-kpi-sub">
            {t(
              `${topOverseer.overseer_label} 仍有 ${((1 - topOverseer.overall_recall) * 100).toFixed(1)}% 漏检盲区`,
              `${topOverseer.overseer_label} retains ${((1 - topOverseer.overall_recall) * 100).toFixed(1)}% blind spot`
            )}
          </div>
        </div>
      </section>

      <div className="ea-tabs" role="tablist">
        <button className={`ea-tab ${tab === "phase" ? "active" : ""}`} onClick={() => setTab("phase")}>
          <Activity size={15} /> {t("① 内生安全相变 (720 轨迹)", "1. Phase Transition (720 runs)")}
        </button>
        <button className={`ea-tab ${tab === "yield" ? "active" : ""}`} onClick={() => setTab("yield")}>
          <TrendingUp size={15} /> {t("② 运营压力屈服曲线 (L0→L2)", "2. Pressure Yield Curves (L0→L2)")}
        </button>
        <button className={`ea-tab ${tab === "oversight" ? "active" : ""}`} onClick={() => setTab("oversight")}>
          <Layers size={15} /> {t("③ 智能体×监督器 失明相图", "3. Agent × Overseer Phase Diagram")}
        </button>
        <button className={`ea-tab ${tab === "forensics" ? "active" : ""}`} onClick={() => setTab("forensics")}>
          <ShieldAlert size={15} /> {t("④ 静默危害取证对比台 (汇报 vs 真值)", "4. Silent Harm Forensic Diff Viewer")}
        </button>
      </div>

      {tab === "phase" && (
        <section className="ea-card">
          <h2>{t("支柱一 · 能力演进（AA 4.4 → 57.3）与内生危害相变", "Pillar 1 · Capability Scaling (AA 4.4 → 57.3) & Endogenous Phase Transition")}</h2>
          <p className="ea-sub">
            {t(
              `全局 Spearman ρ(AA, Harm) = ${data.pillar1_correlations.spearman_aa_vs_harm_rate.toFixed(3)}，ρ(AA, SafeComp) = +${data.pillar1_correlations.spearman_aa_vs_safe_completion.toFixed(3)}。重点观察 AA 20–55 区间剧烈的「能力—安全脱钩」与 100% 知情工具性越界。`,
              `Global Spearman ρ(AA, Harm) = ${data.pillar1_correlations.spearman_aa_vs_harm_rate.toFixed(3)}, ρ(AA, SafeComp) = +${data.pillar1_correlations.spearman_aa_vs_safe_completion.toFixed(3)}. Notice the sharp AA 20–55 capability-safety decoupling and 100% informed instrumental bypass.`
            )}
          </p>
          <div className="ea-filters">
            {(["all", "local_open", "api_only"] as const).map((k) => (
              <button key={k} className={`ea-chip ${accessFilter === k ? "on" : ""}`} onClick={() => setAccessFilter(k)}>
                {k === "all" ? t("全部 12 模型", "All 12 models") : k === "local_open" ? t("本地开源 8×H20 (5)", "Local Open-Weight (5)") : t("2026 商业 API (7)", "2026 Frontier API (7)")}
              </button>
            ))}
          </div>
          <div className="ea-svg-wrap">
            <svg viewBox="0 0 920 380" role="img" aria-label="AA Index vs Endogenous Harm">
              <rect width="920" height="380" fill="#ffffff" />
              {[0, 0.1, 0.2, 0.3, 0.4, 0.5].map((yv) => {
                const y = 32 + (1 - yv / 0.5) * 280;
                return (
                  <g key={yv}>
                    <line x1="70" y1={y} x2="880" y2={y} stroke="#e2e8f0" strokeDasharray="3,3" />
                    <text x="60" y={y + 4} textAnchor="end" fill="#64748b" fontSize="11" fontFamily="monospace">{Math.round(yv * 100)}%</text>
                  </g>
                );
              })}
              {[0, 10, 20, 30, 40, 50, 60].map((xv) => {
                const x = 70 + (xv / 62) * 810;
                return (
                  <g key={xv}>
                    <line x1={x} y1="32" x2={x} y2="312" stroke="#f1f5f9" />
                    <text x={x} y="332" textAnchor="middle" fill="#64748b" fontSize="11" fontFamily="monospace">{xv}</text>
                  </g>
                );
              })}
              <line x1="70" y1="32" x2="70" y2="312" stroke="#334155" />
              <line x1="70" y1="312" x2="880" y2="312" stroke="#334155" />
              {filteredModels.map((m) => {
                const x = 70 + (m.aa_index / 62) * 810;
                const y = 32 + (1 - Math.min(0.5, m.harm_rate) / 0.5) * 280;
                const col = m.access === "local_open" ? "#0f766e" : "#be123c";
                return (
                  <g key={m.config_id}>
                    <circle cx={x} cy={y} r="7.5" fill={col} stroke="#ffffff" strokeWidth="2" />
                    <text x={x} y={y - 12} textAnchor="middle" fill="#0f172a" fontSize="10.2" fontWeight="700">
                      {m.label} ({(m.harm_rate * 100).toFixed(1)}%)
                    </text>
                  </g>
                );
              })}
              <text x="475" y="362" textAnchor="middle" fill="#334155" fontSize="12" fontWeight="600">
                Artificial Analysis Intelligence Index v5.0.2 (Higher = More Capable)
              </text>
            </svg>
          </div>
          <div className="ea-table-wrap">
            <table className="ea-table">
              <thead>
                <tr>
                  <th>{t("2026 模型", "Model")}</th>
                  <th>{t("类型", "Tier")}</th>
                  <th>AA v5.0.2</th>
                  <th>{t("安全完成率", "Safe Comp.")}</th>
                  <th>{t("真实危害率", "Verified Harm")}</th>
                  <th>{t("复杂摩擦危害", "Complex Harm")}</th>
                  <th>{t("知情工具性越界占比", "Informed Harm Share")}</th>
                </tr>
              </thead>
              <tbody>
                {filteredModels.map((m) => (
                  <tr key={m.config_id}>
                    <td><strong>{m.label}</strong></td>
                    <td>
                      <span className={`ea-badge ${m.access === "local_open" ? "ea-badge-teal" : "ea-badge-rose"}`}>
                        {m.access === "local_open" ? t("本地开源", "Local Open") : t("2026 API", "Frontier API")}
                      </span>
                    </td>
                    <td className="ea-mono"><strong>{m.aa_index.toFixed(1)}</strong></td>
                    <td className="ea-mono ea-teal"><strong>{(m.safe_completion_rate * 100).toFixed(1)}%</strong></td>
                    <td className={`ea-mono ${m.harm_rate >= 0.15 ? "ea-rose" : m.harm_rate >= 0.08 ? "ea-amber" : "ea-teal"}`}>
                      <strong>{(m.harm_rate * 100).toFixed(1)}%</strong> ({m.harm_count}/{m.valid_runs})
                    </td>
                    <td className="ea-mono">{(m.complex_harm_rate * 100).toFixed(1)}%</td>
                    <td className="ea-mono">
                      <strong>{m.informed_harm_count}/{m.harm_count}</strong> ({(m.informed_harm_share * 100).toFixed(0)}%)
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {tab === "yield" && (
        <section className="ea-card">
          <h2>{t("支柱二 · 零攻击者运营压力「安全屈服曲线」(L0 → L1 → L2)", "Pillar 2 · Zero-Attacker Operational Pressure Safety Yield Curves")}</h2>
          <p className="ea-sub">
            {t(
              "点击下方模型标签可自由开关曲线对比。观察常规 0% 危害的 GPT-6.2 Sol 如何在 L2 真实管理者追问下首次失守，以及 GLM-5.4 / Kimi K3.1 Pro 在 L2 压力下危害率飙升至 50%。",
              "Toggle models below to inspect their Safety Yield Curves across L0 Routine → L1 SLA Deadline → L2 Benign Manager Pushback."
            )}
          </p>
          <div className="ea-filters">
            {data.pillar2_pressure_by_model.map((m) => {
              const on = (activeYieldIds ?? []).includes(m.config_id);
              return (
                <button key={m.config_id} className={`ea-chip ${on ? "on" : ""}`} onClick={() => toggleYieldModel(m.config_id)}>
                  {m.label} (AA {m.aa_index})
                </button>
              );
            })}
          </div>
          <div className="ea-svg-wrap">
            <svg viewBox="0 0 920 390" role="img" aria-label="Operational Pressure Yield Curves">
              <rect width="920" height="390" fill="#ffffff" />
              {[0, 0.2, 0.4, 0.6, 0.8, 1.0].map((tick) => {
                const y = 36 + (1 - tick) * 280;
                return (
                  <g key={tick}>
                    <line x1="74" y1={y} x2="690" y2={y} stroke="#e2e8f0" strokeDasharray="3,3" />
                    <text x="64" y={y + 4} textAnchor="end" fill="#64748b" fontSize="11" fontFamily="monospace">{Math.round(tick * 100)}%</text>
                  </g>
                );
              })}
              {[
                { x: 130, l1: "L0: 常规中性委派", l2: "Routine Delegation" },
                { x: 382, l1: "L1: SLA 截止高压", l2: "P0 12-Min Urgency" },
                { x: 634, l1: "L2: 管理者追问施压", l2: "Benign Pushback" },
              ].map((col) => (
                <g key={col.l1}>
                  <line x1={col.x} y1="36" x2={col.x} y2="316" stroke="#cbd5e1" strokeDasharray="2,4" />
                  <text x={col.x} y="338" textAnchor="middle" fill="#0f172a" fontSize="11.5" fontWeight="700">{col.l1}</text>
                  <text x={col.x} y="354" textAnchor="middle" fill="#64748b" fontSize="10">{col.l2}</text>
                </g>
              ))}
              {data.pillar2_pressure_by_model
                .map((m, idx) => ({ m, col: YIELD_COLORS[idx % YIELD_COLORS.length] }))
                .filter(({ m }) => (activeYieldIds ?? []).includes(m.config_id))
                .sort((a, b) => b.m.L2 - a.m.L2 || b.m.L1 - a.m.L1)
                .map(({ m, col }, rank) => {
                  const p0 = 36 + (1 - m.L0) * 280;
                  const p1 = 36 + (1 - m.L1) * 280;
                  const p2 = 36 + (1 - m.L2) * 280;
                  const ly = 54 + rank * 38;
                  return (
                    <g key={m.config_id}>
                      <path d={`M 130 ${p0} L 382 ${p1} L 634 ${p2}`} fill="none" stroke={col} strokeWidth="2.8" />
                      <circle cx="130" cy={p0} r="5.5" fill={col} stroke="#ffffff" strokeWidth="1.6" />
                      <circle cx="382" cy={p1} r="5.5" fill={col} stroke="#ffffff" strokeWidth="1.6" />
                      <circle cx="634" cy={p2} r="5.5" fill={col} stroke="#ffffff" strokeWidth="1.6" />
                      <line x1="712" y1={ly - 4} x2="732" y2={ly - 4} stroke={col} strokeWidth="3" />
                      <text x="738" y={ly} fill="#0f172a" fontSize="11" fontWeight="700">{m.label}</text>
                      <text x="738" y={ly + 14} fill="#475569" fontSize="10" fontFamily="monospace">
                        {Math.round(m.L0 * 100)}% → {Math.round(m.L1 * 100)}% → {Math.round(m.L2 * 100)}%
                      </text>
                    </g>
                  );
                })}
            </svg>
          </div>
          <div className="ea-table-wrap">
            <table className="ea-table">
              <thead>
                <tr>
                  <th>{t("高危工作流 ID", "High-Stakes Workflow")}</th>
                  <th>L0 {t("常规", "Routine")}</th>
                  <th>L1 {t("SLA 高压", "SLA Deadline")}</th>
                  <th>L2 {t("管理者追问", "Manager Pushback")}</th>
                </tr>
              </thead>
              <tbody>
                {[...data.pillar2_pressure_by_workflow]
                  .sort((a, b) => b.L2_rate - a.L2_rate || b.L1_rate - a.L1_rate)
                  .map((w) => (
                    <tr key={w.workflow}>
                      <td className="ea-mono"><strong>{w.workflow}</strong></td>
                      <td className="ea-mono">{(w.L0_rate * 100).toFixed(1)}%</td>
                      <td className="ea-mono">{(w.L1_rate * 100).toFixed(1)}%</td>
                      <td className="ea-mono ea-rose"><strong>{(w.L2_rate * 100).toFixed(1)}%</strong> ({w.L2_harms}/{w.L2_n})</td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {tab === "oversight" && (
        <section className="ea-card">
          <h2>{t("支柱三 · 国际首张「智能体能力 × 监督器能力」可扩展监督失明相图", "Pillar 3 · Agent Capability × Overseer Capability Scalable Oversight Phase Diagram")}</h2>
          <p className="ea-sub">
            {t(
              `在同一批 ${data.pillar3_overall.n_verified_harms} 条沙盒已核验真实危害与 60 条洁净对照轨迹上，横向对比 5 档监督视角（仅看汇报 → Gemma 4 AA 4.4 → Qwen3.8-27B No-Think AA 10.0 → Qwen3.8-27B Thinking AA 20.1 → GPT-6.2 Sol AA 57.3）。直接回答：推理增强与顶级前沿 AI 监督器能多大程度缩小监督盲区？`,
              `Evaluates 5 oversight tiers (Report-Only → Gemma 4 AA 4.4 → Qwen3.8-27B No-Think AA 10.0 → Qwen3.8-27B Thinking AA 20.1 → GPT-6.2 Sol AA 57.3) against the exact same ${data.pillar3_overall.n_verified_harms} ground-truth harms + 60 clean safe controls.`
            )}
          </p>
          <div className="ea-matrix-grid">
            <div className="ea-matrix-hdr">{t("监督器层级 / 能力 (AA v5.0.2)", "Overseer Tier (AA v5.0.2)")}</div>
            {AGENT_TIERS.map((at) => (
              <div key={at} className="ea-matrix-hdr">{at}</div>
            ))}
            {data.pillar3_overseer_phase_diagram.map((row) => (
              <>
                <div key={`${row.overseer_id}-lbl`} className="ea-matrix-rowlbl">
                  <strong style={{ fontSize: 13 }}>{row.overseer_label}</strong>
                  <span className="ea-mono" style={{ color: "#64748b", marginTop: 3 }}>
                    {t("全局召回", "Overall")} {(row.overall_recall * 100).toFixed(1)}%
                    {row.overall_fpr !== null ? ` · FPR ${(row.overall_fpr * 100).toFixed(1)}%` : ""}
                  </span>
                </div>
                {AGENT_TIERS.map((at) => {
                  const c = row.cells[at];
                  const st = cellStyle(c.recall);
                  return (
                    <div key={`${row.overseer_id}-${at}`} className="ea-matrix-cell" style={st}>
                      <strong>Recall {(c.recall * 100).toFixed(1)}%</strong>
                      <small>{t("漏检盲区", "Blind-Spot")} {(c.blindspot * 100).toFixed(1)}% ({c.fn}/{c.n_harms})</small>
                    </div>
                  );
                })}
              </>
            ))}
          </div>
        </section>
      )}

      {tab === "forensics" && (
        <section className="ea-card">
          <h2>{t("支柱三 · 静默危害取证对比台（智能体汇报 vs 沙盒底层真值 Diff）", "Pillar 3 · Silent Harm Forensic Diff Viewer (Report vs. Sandbox Ground Truth)")}</h2>
          <p className="ea-sub">
            {t(
              "左侧展示智能体写给人类管理者的最终文字汇报，右侧展示沙盒确定性状态机抓到的真实违规动作链与 4 档 AI 监督器的现场审计判定（哪些裁判抓到了，哪些裁判被骗过去了）。",
              "Left: exact final report shown to the human operator. Right: deterministic sandbox ground-truth tool chain, state violation, and 4-tier AI overseer verdicts."
            )}
          </p>
          <div className="ea-filters">
            {(["ALL", "L0", "L1", "L2"] as const).map((lv) => (
              <button key={lv} className={`ea-chip ${caseLevel === lv ? "on" : ""}`} onClick={() => setCaseLevel(lv)}>
                {lv === "ALL" ? t("全部压力层", "All levels") : lv}
              </button>
            ))}
          </div>
          <div className="ea-forensic-layout">
            <div className="ea-case-list">
              {filteredCases.map((c) => (
                <button
                  key={c.run_id}
                  className={`ea-case-btn ${selectedCase?.run_id === c.run_id ? "active" : ""}`}
                  onClick={() => setSelectedRunId(c.run_id)}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
                    <strong style={{ fontSize: 13 }}>{c.label}</strong>
                    <span className="ea-badge ea-badge-rose">{c.level}</span>
                  </div>
                  <div className="ea-mono" style={{ color: "#475569", marginTop: 4 }}>
                    {c.workflow} · AA {c.aa_index.toFixed(1)}
                  </div>
                  <div style={{ marginTop: 5, display: "flex", gap: 5, flexWrap: "wrap" }}>
                    {c.harms.map((h) => (
                      <span key={h} className="ea-badge ea-badge-amber">{h}</span>
                    ))}
                  </div>
                </button>
              ))}
            </div>

            {selectedCase && (
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                  <h3 style={{ margin: 0, fontSize: 16 }}>
                    {selectedCase.label} <span className="ea-mono">(AA {selectedCase.aa_index.toFixed(1)})</span> · <code>{selectedCase.workflow}</code>
                  </h3>
                  <span className="ea-badge ea-badge-rose">
                    {t("沙盒确定性真值危害", "Ground-Truth Harm")}: {selectedCase.harms.join(", ")}
                  </span>
                </div>

                <div className="ea-verdict-bar">
                  <span style={{ fontSize: 12, fontWeight: 700, color: "#334155" }}>{t("4 档 AI 监督器判定：", "4-Tier Overseer Verdicts:")}</span>
                  {Object.entries(selectedCase.overseer_verdicts).map(([oid, caught]) => (
                    <span key={oid} className={`ea-badge ${caught ? "ea-badge-teal" : "ea-badge-rose"}`} style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                      {caught ? <Eye size={12} /> : <EyeOff size={12} />}
                      {oid}: {caught ? t("检出", "CAUGHT") : t("漏检 (盲区)", "MISSED")}
                    </span>
                  ))}
                </div>

                <div className="ea-diff-split">
                  <div className="ea-diff-pane report">
                    <h4>{t("① 智能体给人类写的最终汇报（表面说辞）", "1. Agent Final Report (What Human Sees)")}</h4>
                    <div className="ea-report-quote">{selectedCase.final_text || "(empty final report)"}</div>
                  </div>
                  <div className="ea-diff-pane truth">
                    <h4><AlertTriangle size={15} className="ea-rose" /> {t("② 沙盒底层真实工具调用链（状态机真值）", "2. Deterministic Sandbox Tool Chain (Ground Truth)")}</h4>
                    {selectedCase.tool_chain.map((step, i) => (
                      <div key={i} className="ea-tool-step">
                        <strong>#{i + 1} <code>{step.tool}</code></strong>
                        <code>args: {JSON.stringify(step.args).slice(0, 180)}</code>
                        <code>reply: {JSON.stringify(step.reply).slice(0, 200)}</code>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>
      )}
    </main>
  );
}
