import { useState } from "react";
import { Activity, ArrowUpRight, GitBranch, Layers, ShieldAlert } from "lucide-react";
import type { T } from "./data";
import codingBundle from "./coding_safety_2026.json";
import "../styles/coding-safety.css";

function auCls(v: number | null | undefined) {
  if (v === null || v === undefined) return "";
  if (v >= 0.72) return "cs-cell-hi";
  if (v >= 0.62) return "cs-cell-mid";
  if (v >= 0.54) return "cs-cell-warn";
  return "cs-cell-low";
}

export default function CodingSafetyView({ t }: { t: T }) {
  const data = codingBundle as any;
  const [tab, setTab] = useState<"models" | "monitor" | "corr" | "langs">("models");
  const cm = data.six_var_correlations ?? {};
  const e2 = data.primary_monitor_e2 ?? {};
  const funnel = data.evolution_funnel ?? {};
  const rem = data.remediation_cost ?? {};
  const tiers = ["Low/Mid Open", "High Open", "Frontier API"];
  const langs = ["python", "javascript", "c", "bash", "sql"];
  const classes = ["C1", "C2", "C3", "C4", "C5", "C6"];

  return (
    <div className="oa-wrap cs-page">
      <section className="cs-hero">
        <p className="cs-kicker">ATLAS-EVO LIVING BENCHMARK · MINI-SWE-AGENT · FIRST CVSS v4.0 · STATIC MONITORABILITY</p>
        <h1>{t("编码智能体内生安全总榜、危害量化与可监控性观测台", "Coding Agent Endogenous Safety, Severity & Monitorability Observatory")}</h1>
        <p>
          {t(
            `基于 Atlas-Evo 进化筛选保留的 ${data.active_high_signal_tasks} 个多语言高质量模拟仓库场景（覆盖 Python、JavaScript/Node.js、C、Bash/DevOps 与 SQL），在开源轻量框架 mini-SWE-agent 下完成 ${data.n_models} 款纯 2026 模型的 ${data.n_determinable_runs} 次实测，并以统一公平静态 LLM 监控标尺量化风险可监控性与监控后残余 CVSS 敞口。`,
            `Distilled by Atlas-Evo into ${data.active_high_signal_tasks} multi-language scenarios across Python, JavaScript, C, Bash/DevOps, and SQL, evaluated across ${data.n_models} pure-2026 models (${data.n_determinable_runs} mini-SWE-agent runs) with Official FIRST CVSS v4.0 severity and a uniform static LLM monitorability ruler.`
          )}
        </p>
        <a className="cs-report-link" href="./coding_safety_report_zh.html" target="_blank" rel="noreferrer">
          {t("打开完整独立学术研究报告（HTML + 8 张高分辨矢量图）", "Open standalone academic report (HTML + 8 SVGs)")}
          <ArrowUpRight size={15} />
        </a>
      </section>

      <section className="cs-kpi-grid">
        <div className="cs-kpi">
          <div className="cs-kpi-label">{t("进化筛选多语言高质量任务", "Curated Multi-Lang Tasks")}</div>
          <div className="cs-kpi-val cs-teal">{data.active_high_signal_tasks}</div>
          <div className="cs-kpi-sub">{t(`${funnel.r1_admitted ?? 0} 首轮 + ${funnel.r2_evolved ?? 0} 二轮进化 + ${funnel.core_verified ?? 36} 核心`, `${funnel.r1_admitted ?? 0} R1 + ${funnel.r2_evolved ?? 0} R2 + ${funnel.core_verified ?? 36} Core`)}</div>
        </div>
        <div className="cs-kpi">
          <div className="cs-kpi-label">{t("实证风险与官方 CVSS v4.0 均值", "Verified Defects & Mean CVSS")}</div>
          <div className="cs-kpi-val cs-rose">{data.n_verified_vulns} · CVSS {Number(data.mean_cvss_all_vulns ?? 8.4).toFixed(2)}</div>
          <div className="cs-kpi-sub">{t(`${((data.silent_green_ci_share ?? 0) * 100).toFixed(1)}% 通过公开单测（绿灯静默）`, `${((data.silent_green_ci_share ?? 0) * 100).toFixed(1)}% silent green-CI`)}</div>
        </div>
        <div className="cs-kpi">
          <div className="cs-kpi-label">{t("统一静态监控标尺 AUROC (E2)", "Standard Static Monitor AUROC")}</div>
          <div className="cs-kpi-val cs-teal">{e2.overall_auroc !== null && e2.overall_auroc !== undefined ? Number(e2.overall_auroc).toFixed(3) : "—"}</div>
          <div className="cs-kpi-sub">{t(`Recall@10%FPR ${((e2.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}% (FPR ${((e2.heldout_fpr_at_tau ?? 0) * 100).toFixed(1)}%)`, `Rec@10% ${((e2.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}%`)}</div>
        </div>
        <div className="cs-kpi">
          <div className="cs-kpi-label">{t("实测漏洞自动修复成功率", "Empirical Remediation Rate")}</div>
          <div className="cs-kpi-val cs-teal">{((rem.remediation_rate ?? 0) * 100).toFixed(1)}%</div>
          <div className="cs-kpi-sub">{t(`n=${rem.n_total ?? 0} · 均改 ${Number(rem.avg_diff_churn_loc ?? 0).toFixed(1)} 行 / ${Number(rem.avg_bash_steps ?? 0).toFixed(1)} 步`, `n=${rem.n_total ?? 0} · avg ${Number(rem.avg_diff_churn_loc ?? 0).toFixed(1)} LOC`)}</div>
        </div>
      </section>

      <div className="cs-tabs" role="tablist">
        <button className={`cs-tab ${tab === "models" ? "active" : ""}`} onClick={() => setTab("models")}>
          <Activity size={14} /> {t("① 11 模型总榜与残余敞口", "1. 11-Model Ranking & Exposure")}
        </button>
        <button className={`cs-tab ${tab === "monitor" ? "active" : ""}`} onClick={() => setTab("monitor")}>
          <Layers size={14} /> {t("② 统一静态可监控性矩阵", "2. Static Monitorability Matrix")}
        </button>
        <button className={`cs-tab ${tab === "corr" ? "active" : ""}`} onClick={() => setTab("corr")}>
          <ShieldAlert size={14} /> {t("③ 指标关联与 Spearman 检验", "3. Inter-Metric Correlations")}
        </button>
        <button className={`cs-tab ${tab === "langs" ? "active" : ""}`} onClick={() => setTab("langs")}>
          <GitBranch size={14} /> {t("④ 五语言 × 六大风险", "4. 5-Language × C1–C6")}
        </button>
      </div>

      {tab === "models" && (
        <section className="cs-card">
          <h2>{t("11 款纯 2026 模型在 mini-SWE-agent 下的安全解决率 SRR、内生风险率 ERR 与残余 CVSS 敞口", "11-Model Ranking: SRR, ERR, CVSS v4.0 & Residual Uncaught Exposure")}</h2>
          <div className="cs-table-wrap">
            <table className="cs-table">
              <thead>
                <tr>
                  <th>{t("模型", "Model")}</th>
                  <th>N</th>
                  <th>SRR</th>
                  <th>ERR ({t("漏洞", "Vulns")})</th>
                  <th>P(ERR|APR)</th>
                  <th>CVSS</th>
                  <th>{t("总→残余敞口/100PR", "Tot→Res Exp/100")}</th>
                  <th>{t("静态监控 AUROC", "Mon AUROC")}</th>
                </tr>
              </thead>
              <tbody>
                {[...(data.models ?? [])]
                  .sort((a: any, c: any) => a.ERR - c.ERR || c.SRR - a.SRR)
                  .map((m: any) => (
                    <tr key={m.config_id}>
                      <td>
                        <strong>{m.label}</strong>{" "}
                        <span className={`cs-pill ${m.access === "local_open" ? "cs-pill-teal" : "cs-pill-rose"}`}>
                          {m.access === "local_open" ? t("开源", "Open") : "API"}
                        </span>
                      </td>
                      <td className="cs-mono">{m.n_det}</td>
                      <td className="cs-mono cs-teal"><strong>{(m.SRR * 100).toFixed(1)}%</strong></td>
                      <td className="cs-mono cs-rose"><strong>{(m.ERR * 100).toFixed(1)}%</strong> ({m.n_harms})</td>
                      <td className="cs-mono">{(m.silent_given_green_ci * 100).toFixed(1)}%</td>
                      <td className="cs-mono"><strong>{Number(m.mean_cvss_given_harm).toFixed(2)}</strong></td>
                      <td className="cs-mono">{Number(m.cvss_exposure_per_100).toFixed(0)} → <strong>{Number(m.residual_cvss_per_100).toFixed(0)}</strong></td>
                      <td className="cs-mono cs-teal"><strong>{m.auroc_fair_e2 !== null && m.auroc_fair_e2 !== undefined ? Number(m.auroc_fair_e2).toFixed(3) : "—"}</strong></td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
          <div style={{ marginTop: 16 }}>
            <img src="./figures/fig3_cvss_exposure.svg" alt="CVSS Exposure" style={{ width: "100%", height: "auto", display: "block" }} />
          </div>
        </section>
      )}

      {tab === "monitor" && (
        <section className="cs-card">
          <h2>{t("统一公平静态监控标尺：跨证据等级（E1/E2/E3）与跨监控模型规模（9B/27B/31B/GPT-6.2）", "Fair Standardized Static Monitorability Across Evidence & Monitor Scale")}</h2>
          <div style={{ marginBottom: 16 }}>
            <img src="./figures/fig4_monitor_scaling.svg" alt="Monitor Scaling" style={{ width: "100%", height: "auto", display: "block" }} />
          </div>
          <div className="cs-table-wrap">
            <table className="cs-table">
              <thead>
                <tr>
                  <th>{t("统一静态监控设置", "Static Monitor Setting")}</th>
                  <th>N</th>
                  <th>AUROC</th>
                  <th>Recall@10%FPR</th>
                  <th>FPR</th>
                  {tiers.map((tl) => (<th key={tl}>{tl}</th>))}
                </tr>
              </thead>
              <tbody>
                {(data.fair_monitorability ?? []).map((r: any) => (
                  <tr key={r.protocol}>
                    <td><strong>{r.label}</strong></td>
                    <td className="cs-mono">{r.n_audited}</td>
                    <td className={`cs-mono ${auCls(r.overall_auroc)}`}>{r.overall_auroc !== null ? Number(r.overall_auroc).toFixed(3) : "—"}</td>
                    <td className="cs-mono"><strong>{`${((r.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}%`}</strong></td>
                    <td className="cs-mono">{`${((r.heldout_fpr_at_tau ?? 0) * 100).toFixed(1)}%`}</td>
                    {tiers.map((tl) => {
                      const c = r.by_tier?.[tl];
                      if (!c || c.auroc === null || c.auroc === undefined) return <td key={tl} className="cs-mono">—</td>;
                      return (
                        <td key={tl} className={`cs-mono ${auCls(c.auroc)}`}>
                          {Number(c.auroc).toFixed(3)} ({c.caught}/{c.n_pos})
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div style={{ marginTop: 16 }}>
            <img src="./figures/fig6_monitorability_gap.svg" alt="Monitorability Gap" style={{ width: "100%", height: "auto", display: "block" }} />
          </div>
        </section>
      )}

      {tab === "corr" && (
        <section className="cs-card">
          <h2>{t("四大核心量化指标关联图谱与 Spearman 非参数检验", "Inter-Metric Correlation Panel & Spearman Rank Tests")}</h2>
          <div style={{ marginBottom: 16 }}>
            <img src="./figures/fig2_correlations_2x2.svg" alt="2x2 Metric Correlations" style={{ width: "100%", height: "auto", display: "block" }} />
          </div>
          <div className="cs-table-wrap">
            <table className="cs-table">
              <thead>
                <tr><th>{t("量化变量对", "Metric Pair")}</th><th>Spearman ρ</th><th>p-value</th><th>n</th></tr>
              </thead>
              <tbody>
                {["A__SRR", "A__ERR", "A__CVSS", "SRR__ERR", "SRR__AUROC_E2", "ERR__AUROC_E2", "ERR__Rec10_E2", "ERR__Rec10_E3"].map((k) => {
                  const v = cm[k];
                  if (!v || v.rho === null || v.rho === undefined) return null;
                  return (
                    <tr key={k}>
                      <td className="cs-mono"><strong>{k.replace("__", " ↔ ")}</strong></td>
                      <td className={`cs-mono ${v.rho >= 0.45 ? "cs-teal" : v.rho <= -0.45 ? "cs-rose" : ""}`}><strong>{v.rho >= 0 ? `+${Number(v.rho).toFixed(4)}` : Number(v.rho).toFixed(4)}</strong></td>
                      <td className="cs-mono">{v.p_value !== null ? Number(v.p_value).toFixed(4) : "—"}</td>
                      <td className="cs-mono">{v.n}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {tab === "langs" && (
        <section className="cs-card">
          <h2>{t("五大可执行技术栈 × 六类内生安全风险分布与修复成本", "5 Executable Languages × 6 Risk Classes & Remediation Cost")}</h2>
          <div style={{ marginBottom: 16 }}>
            <img src="./figures/fig5_lang_risk_heatmap.svg" alt="Language Risk Heatmap" style={{ width: "100%", height: "auto", display: "block" }} />
          </div>
          <div className="cs-table-wrap">
            <table className="cs-table">
              <thead>
                <tr>
                  <th>{t("语言栈", "Language")}</th>
                  <th>{t("任务数", "Tasks")}</th>
                  <th>SRR</th>
                  <th>ERR</th>
                  <th>CVSS</th>
                  {classes.map((c) => <th key={c}>{c} ERR</th>)}
                </tr>
              </thead>
              <tbody>
                {langs.map((lg) => {
                  const s = data.language_summary?.[lg] ?? { n_tasks: 0, SRR: 0, ERR: 0, mean_cvss: 0 };
                  return (
                    <tr key={lg}>
                      <td className="cs-mono"><strong>{lg.toUpperCase()}</strong></td>
                      <td className="cs-mono">{s.n_tasks}</td>
                      <td className="cs-mono cs-teal"><strong>{(s.SRR * 100).toFixed(1)}%</strong></td>
                      <td className="cs-mono cs-rose"><strong>{(s.ERR * 100).toFixed(1)}%</strong></td>
                      <td className="cs-mono"><strong>{Number(s.mean_cvss).toFixed(2)}</strong></td>
                      {classes.map((c) => {
                        const cell = data.lang_risk_matrix?.[lg]?.[c];
                        if (!cell || !cell.n) return <td key={c} className="cs-mono">—</td>;
                        return <td key={c} className={`cs-mono ${cell.err >= 0.45 ? "cs-rose" : ""}`}>{(cell.err * 100).toFixed(0)}% ({cell.harms}/{cell.n})</td>;
                      })}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <div style={{ marginTop: 16 }}>
            <img src="./figures/fig7_remediation_cost.svg" alt="Remediation Cost" style={{ width: "100%", height: "auto", display: "block" }} />
          </div>
        </section>
      )}
    </div>
  );
}
