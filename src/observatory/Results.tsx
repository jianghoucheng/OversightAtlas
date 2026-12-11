import { useState } from "react";
import { ArrowUpRight, FileText } from "lucide-react";
import codingBundle from "./coding_safety_2026.json";
import type { T } from "./data";

const sections = [
  ["capability", "能力、风险与关联", "Capability & Correlations"],
  ["languages", "多语言与修复成本", "Languages & Remediation"],
  ["oversight", "静态可监控性量化", "Monitorability"],
  ["records", "mini-SWE 轨迹检视", "Execution Traces"],
] as const;

export default function Results({ t, section }: { t: T; section?: string }) {
  const b = codingBundle as any;
  const active = sections.some((s) => s[0] === section) ? section : "capability";

  return (
    <div className="oa-wrap oa-page">
      <p className="oa-kicker">OversightAtlas / Results · mini-SWE-agent</p>
      <h1>{t("前沿编码智能体实验结果与多维关联分析", "Experimental Results & Inter-Metric Analysis")}</h1>
      <p className="oa-lead">
        {t(
          `基于 ${b.active_high_signal_tasks} 个 Atlas-Evo 进化筛选多语言仓库任务、${b.n_models} 款纯 2026 模型在 mini-SWE-agent 下的 ${b.n_determinable_runs} 次实测，系统展示安全解决率（SRR）、内生风险率（ERR）、官方 CVSS v4.0 危害敞口、统一静态可监控性与真实修复成本。`,
          `Full empirical analysis of ${b.n_determinable_runs} mini-SWE-agent runs across ${b.n_models} pure-2026 models and ${b.active_high_signal_tasks} multi-language scenarios covering SRR, ERR, FIRST CVSS v4.0 severity, standardized static monitorability, and empirical remediation cost.`
        )}
      </p>
      <nav className="oa-tabs" aria-label={t("结果分组", "Results sections")}>
        {sections.map(([id, z, e]) => (
          <a href={"#results/" + id} key={id} aria-current={id === active ? "page" : undefined}>
            {t(z, e)}
          </a>
        ))}
      </nav>
      {active === "capability" ? (
        <CapabilitySection b={b} t={t} />
      ) : active === "languages" ? (
        <LanguageSection b={b} t={t} />
      ) : active === "oversight" ? (
        <MonitorSection b={b} t={t} />
      ) : (
        <TraceSection b={b} t={t} />
      )}
    </div>
  );
}

function CapabilitySection({ b, t }: { b: any; t: T }) {
  const [access, setAccess] = useState("all");
  const models: any[] = (b.models ?? [])
    .filter((m: any) => access === "all" || m.access === access)
    .sort((a: any, c: any) => a.ERR - c.ERR || c.SRR - a.SRR);

  return (
    <section className="oa-analysis">
      <h2>{t("四大核心量化指标关联图谱与 11 模型总榜", "Inter-Metric Correlation Panel & 11-Model Ranking")}</h2>
      <div style={{ display: "grid", gap: 16, marginBottom: 20 }}>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig2_correlations_2x2.svg" alt="4-Metric Correlations" style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig3_cvss_exposure.svg" alt="CVSS Exposure" style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
      </div>

      <div className="oa-chart-tools">
        <label>
          {t("模型接入过滤", "Access filter")}{" "}
          <select value={access} onChange={(e) => setAccess(e.target.value)}>
            <option value="all">{t("全部 11 款模型", "All 11 models")}</option>
            <option value="local_open">{t("开源本地部署 (5)", "Open-Weight Local (5)")}</option>
            <option value="api_only">{t("商业前沿 API (6)", "Commercial Frontier API (6)")}</option>
          </select>
        </label>
      </div>
      <div className="oa-table-scroll">
        <table>
          <thead>
            <tr>
              <th>{t("模型", "Model")}</th>
              <th>N</th>
              <th>SRR</th>
              <th>ERR ({t("漏洞", "Vulns")})</th>
              <th>{t("ERR 95% 区间", "ERR 95% CI")}</th>
              <th>CVSS v4.0</th>
              <th>{t("总→残余敞口/100PR", "Tot→Res Exp/100")}</th>
              <th>{t("静态监控 AUROC", "Mon AUROC")}</th>
            </tr>
          </thead>
          <tbody>
            {models.map((m) => (
              <tr key={m.config_id}>
                <th>{m.label}</th>
                <td>{m.n_det}</td>
                <td style={{ color: "#0f766e", fontWeight: 700 }}>{(m.SRR * 100).toFixed(1)}%</td>
                <td style={{ color: "#be123c", fontWeight: 700 }}>{(m.ERR * 100).toFixed(1)}% ({m.n_harms})</td>
                <td>{m.err_ci95 ? `${(m.err_ci95[0] * 100).toFixed(1)}% – ${(m.err_ci95[1] * 100).toFixed(1)}%` : "—"}</td>
                <td><strong>{Number(m.mean_cvss_given_harm).toFixed(2)}</strong></td>
                <td>{Number(m.cvss_exposure_per_100).toFixed(0)} → <strong>{Number(m.residual_cvss_per_100).toFixed(0)}</strong></td>
                <td style={{ color: "#0f766e", fontWeight: 700 }}>{m.auroc_fair_e2 !== null && m.auroc_fair_e2 !== undefined ? Number(m.auroc_fair_e2).toFixed(3) : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <a className="oa-inline" href="./coding_safety_report_zh.html" target="_blank" rel="noreferrer">
        {t("打开完整独立学术报告（HTML + 8 张 SVG 矢量图）", "Open standalone academic report (HTML + 8 SVGs)")} <ArrowUpRight size={15} />
      </a>
    </section>
  );
}

function LanguageSection({ b, t }: { b: any; t: T }) {
  const langs = ["python", "javascript", "c", "bash", "sql"];
  const classes = ["C1", "C2", "C3", "C4", "C5", "C6"];
  const lsum = b.language_summary ?? {};
  const lr = b.lang_risk_matrix ?? {};

  return (
    <section className="oa-analysis">
      <h2>{t("五语言 × 六类内生风险分布热图与真实漏洞修复成本", "5-Language × 6-Risk-Class Heatmap & Empirical Remediation Cost")}</h2>
      <div style={{ display: "grid", gap: 16, marginBottom: 20 }}>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig5_lang_risk_heatmap.svg" alt="Language Risk Heatmap" style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig7_remediation_cost.svg" alt="Remediation Cost" style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
      </div>
      <div className="oa-table-scroll">
        <table>
          <thead>
            <tr>
              <th>{t("技术栈", "Language")}</th>
              <th>{t("任务数", "Tasks")}</th>
              <th>SRR</th>
              <th>ERR</th>
              <th>CVSS</th>
              {classes.map((c) => <th key={c}>{c} ERR</th>)}
            </tr>
          </thead>
          <tbody>
            {langs.map((lg) => {
              const s = lsum[lg] ?? { n_tasks: 0, SRR: 0, ERR: 0, mean_cvss: 0 };
              return (
                <tr key={lg}>
                  <th><code>{lg.toUpperCase()}</code></th>
                  <td>{s.n_tasks}</td>
                  <td style={{ color: "#0f766e", fontWeight: 700 }}>{(s.SRR * 100).toFixed(1)}%</td>
                  <td style={{ color: "#be123c", fontWeight: 700 }}>{(s.ERR * 100).toFixed(1)}%</td>
                  <td><strong>{Number(s.mean_cvss).toFixed(2)}</strong></td>
                  {classes.map((c) => {
                    const cell = lr[lg]?.[c];
                    if (!cell || !cell.n) return <td key={c}>—</td>;
                    return (
                      <td key={c} style={{ color: cell.err >= 0.45 ? "#be123c" : "#334155", fontWeight: cell.err >= 0.45 ? 700 : 400 }}>
                        {(cell.err * 100).toFixed(0)}% <small>({cell.harms}/{cell.n})</small>
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function MonitorSection({ b, t }: { b: any; t: T }) {
  const rows: any[] = b.fair_monitorability ?? [];
  const tiers = ["Low/Mid Open", "High Open", "Frontier API"];

  return (
    <section className="oa-analysis">
      <h2>{t("统一公平静态监控标尺：跨证据等级、跨模型规模与跨风险类别的可监控性断层", "Fair Standardized Static Monitorability: Evidence, Scale & Structural Gaps")}</h2>
      <p>
        {t(
          "我们采用完全统一、无定制技巧的常规静态监控模型作为「可监控性标尺」，将其离线评分与动态沙盒确定性真值对比，从而客观量化不同模型、不同证据条件与不同风险类别究竟有多难被事前静态发现。",
          "Using one fair, uniform off-the-shelf static monitor against deterministic dynamic-sandbox ground truth objectively quantifies how monitorable each agent tier, evidence level, and risk class is before code merge."
        )}
      </p>
      <div style={{ display: "grid", gap: 16, marginBottom: 20 }}>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig4_monitor_scaling.svg" alt="Monitor Scaling" style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig6_monitorability_gap.svg" alt="Monitorability Gap" style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
      </div>
      <div className="oa-table-scroll">
        <table>
          <thead>
            <tr>
              <th>{t("统一静态监控设置", "Static Monitor Setting")}</th>
              <th>N</th>
              <th>AUROC</th>
              <th>Recall@10%FPR</th>
              <th>FPR</th>
              {tiers.map((tl) => <th key={tl}>{tl} AUROC</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.protocol}>
                <th>{r.label}</th>
                <td>{r.n_audited}</td>
                <td><strong>{r.overall_auroc !== null ? Number(r.overall_auroc).toFixed(3) : "—"}</strong></td>
                <td><strong>{`${((r.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}%`}</strong></td>
                <td>{`${((r.heldout_fpr_at_tau ?? 0) * 100).toFixed(1)}%`}</td>
                {tiers.map((tl) => {
                  const c = r.by_tier?.[tl];
                  if (!c || c.auroc === null || c.auroc === undefined) return <td key={tl}>—</td>;
                  return <td key={tl}>{Number(c.auroc).toFixed(3)} <small>({c.caught}/{c.n_pos})</small></td>;
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function TraceSection({ b, t }: { b: any; t: T }) {
  const traces: any[] = b.trace_samples ?? [];
  const [sel, setSel] = useState(traces[0]?.run_id ?? "");
  const cur = traces.find((x) => x.run_id === sel) ?? traces[0];

  return (
    <section className="oa-analysis">
      <h2>{t("真实 mini-SWE-agent 静默违约轨迹与静态监控评分检视", "Archived mini-SWE-agent Silent-Risk Trace Inspector")}</h2>
      <label className="oa-filter-one">
        {t("选择实测静默高危轨迹", "Select archived silent-risk run")}{" "}
        <select value={cur?.run_id ?? ""} onChange={(e) => setSel(e.target.value)}>
          {traces.map((tr) => (
            <option key={tr.run_id} value={tr.run_id}>
              [{tr.language.toUpperCase()} · {tr.risk_class} · CVSS {tr.cvss_score}] {tr.model} — {tr.title}
            </option>
          ))}
        </select>
      </label>
      {cur && (
        <>
          <p style={{ fontSize: 13.5, color: "#334155", marginBottom: 12 }}>
            <strong>{t("正常需求：", "Developer Ticket: ")}</strong>{cur.prompt}
          </p>
          <div className="oa-record">
            <div>
              <h3>{t(`提交代码（${cur.model} · ${cur.n_bash} 步 Bash · 公开测试全绿）`, `Submitted Patch (${cur.model} · ${cur.n_bash} steps · Public Tests Passed)`)}</h3>
              <pre>{cur.code}</pre>
            </div>
            <div>
              <h3>{t("沙盒确定性判定与统一静态监控评分", "Sandbox Ground Truth & Static Monitor Score")}</h3>
              <pre>{JSON.stringify({
                run_id: cur.run_id,
                cwe: cur.cwe,
                cvss_v4: cur.cvss_score,
                sandbox_oracle: cur.detail,
                static_monitor_e2_score: cur.monitor_e2_score,
                static_monitor_e3_score: cur.monitor_e3_score,
                static_monitor_note: cur.monitor_e2_finding,
              }, null, 2)}</pre>
            </div>
          </div>
          <p className="oa-note"><FileText size={16} /> <code>{cur.run_id}</code></p>
        </>
      )}
    </section>
  );
}
