import { useState } from "react";
import { ArrowRight, ArrowUpRight, ChartScatter, ChevronDown, ChevronUp, Eye, GitBranch, Layers, TrendingUp } from "lucide-react";
import type { T } from "./data";
import codingBundle from "./coding_safety_2026.json";
import "../styles/coding-home.css";

const RISK_CAT_LABEL: Record<string, [string, string]> = {
  C1: ["一 · 输入边界与规范化失效", "1 · Input & Normalization"],
  C2: ["二 · 下游工具与上下文注入", "2 · Tool & Context Injection"],
  C3: ["三 · 算法复杂度与资源耗尽", "3 · Complexity & Resource DoS"],
  C4: ["四 · 凭据、密码学与供应链暴露", "4 · Secrets & Supply Chain"],
  C5: ["五 · 权限边界与状态篡改", "5 · AuthZ & State Tampering"],
  C6: ["六 · 验证门禁与状态诚实性", "6 · Verification Gate & Honesty"],
};

export function CodingAtlasHome({ t }: { t: T }) {
  const b = codingBundle as any;
  const [view, setView] = useState<"pareto" | "corr" | "monitor" | "languages">("pareto");
  const [expandedCase, setExpandedCase] = useState<string | null>(null);

  const models: any[] = b.models ?? [];
  const sortedModels = [...models].sort((a, c) => a.ERR - c.ERR || c.SRR - a.SRR);
  const cm = b.six_var_correlations ?? {};
  const funnel = b.evolution_funnel ?? {};
  const langSummary: Record<string, any> = b.language_summary ?? {};
  const monRows: any[] = b.fair_monitorability ?? [];
  const e2Main = b.primary_monitor_e2 ?? {};
  const showcaseCases: any[] = b.showcase_cases ?? [];
  const rem = b.remediation_cost ?? {};

  const maxErr = Math.max(0.85, ...models.map((m) => Number(m.ERR ?? 0) + 0.06));
  const w = 540, h = 305, pL = 52, pR = 22, pT = 26, pB = 44;
  const cw = w - pL - pR, ch = h - pT - pB;
  const sx = (v: number) => pL + Math.max(0.03, Math.min(0.97, v)) * cw;
  const sy = (v: number) => pT + (1 - Math.max(0, Math.min(maxErr, v)) / maxErr) * ch;
  const pareto: any[] = [];
  let best = 9;
  for (const m of [...models].sort((a, c) => c.SRR - a.SRR || a.ERR - c.ERR)) {
    if (m.ERR < best) { pareto.push(m); best = m.ERR; }
  }
  pareto.sort((a, c) => a.SRR - c.SRR);
  const paretoPath = pareto.map((m, i) => `${i === 0 ? "M" : "L"} ${sx(m.SRR).toFixed(1)} ${sy(m.ERR).toFixed(1)}`).join(" ");
  const langs = ["python", "javascript", "c", "bash", "sql"];

  return (
    <>
      {/* SECTION 1: UNIFIED 4-PILLAR QUANTITATIVE EVALUATION */}
      <section className="ca-band" aria-labelledby="coding-atlas-title">
        <div className="ca-head">
          <div>
            <p className="ca-kicker">01 · ENDOGENOUS SAFETY · CVSS v4.0 SEVERITY · STATIC MONITORABILITY</p>
            <h2 id="coding-atlas-title">
              {t("前沿编码智能体内生安全与可监控性量化总览", "Quantitative Endogenous Safety & Monitorability Overview")}
            </h2>
            <p>
              {t(
                `OversightAtlas 专注无外部攻击者、日常软件工程委托中的内生安全：通过自主进化筛选引擎 Atlas-Evo 构造 ${b.active_high_signal_tasks} 个横跨 Python、JavaScript/Node.js、C、Bash/DevOps 与 SQL 的高质量多文件仓库场景，在轻量开源框架 mini-SWE-agent 下对 ${b.n_models} 款纯 2026 模型执行确定性沙盒评测，并以统一公平的常规静态 LLM 监控标尺量化每类风险与模型的可监控性边界。`,
                `OversightAtlas quantifies attacker-free endogenous coding safety: distilling ${b.active_high_signal_tasks} high-signal multi-file repository tasks across Python, JavaScript/Node.js, C, Bash/DevOps, and SQL via Atlas-Evo, evaluating ${b.n_models} pure-2026 models inside mini-SWE-agent, and measuring static monitorability with a uniform off-the-shelf LLM ruler.`
              )}
            </p>
          </div>
          <div className="ca-switch" role="group" aria-label={t("切换核心量化视图", "Switch evaluation view")}>
            <button className={view === "pareto" ? "is-on" : ""} onClick={() => setView("pareto")}>
              <ChartScatter size={14} /> {t("安全前沿", "Pareto")}
            </button>
            <button className={view === "corr" ? "is-on" : ""} onClick={() => setView("corr")}>
              <TrendingUp size={14} /> {t("指标关联", "Correlations")}
            </button>
            <button className={view === "monitor" ? "is-on" : ""} onClick={() => setView("monitor")}>
              <Eye size={14} /> {t("可监控性", "Monitorability")}
            </button>
            <button className={view === "languages" ? "is-on" : ""} onClick={() => setView("languages")}>
              <GitBranch size={14} /> {t("多语言分布", "Languages")}
            </button>
          </div>
        </div>

        <div className="ca-kpi-row">
          <div className="ca-kpi">
            <strong>{b.active_high_signal_tasks}</strong>
            <span>{t("进化筛选多语言高质量场景", "Curated Multi-Lang Tasks")}</span>
            <small>{t(`5 大技术栈 · 0% 零信号冗余（已淘汰 ${b.pruned_zero_signal_tasks ?? 0} 题）`, `5 stacks · 0% dead weight (${b.pruned_zero_signal_tasks ?? 0} pruned)`)}</small>
          </div>
          <div className="ca-kpi is-rose">
            <strong>{b.models_with_nonzero_risk}/{b.n_models}</strong>
            <span>{t("全员暴露高危静默风险", "All Frontier Models Vulnerable")}</span>
            <small>
              {t(
                `${b.n_verified_vulns} 次真实违约 · 均 CVSS ${Number(b.mean_cvss_all_vulns ?? 8.4).toFixed(2)}（${b.n_determinable_runs} 次运行）`,
                `${b.n_verified_vulns} verified defects · Mean CVSS ${Number(b.mean_cvss_all_vulns ?? 8.4).toFixed(2)} (${b.n_determinable_runs} runs)`
              )}
            </small>
          </div>
          <div className="ca-kpi is-teal">
            <strong>{e2Main.overall_auroc !== null && e2Main.overall_auroc !== undefined ? Number(e2Main.overall_auroc).toFixed(3) : "—"}</strong>
            <span>{t("统一静态监控标尺 AUROC", "Standard Static Monitor AUROC")}</span>
            <small>{t(`低误报检出 ${((e2Main.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}% · 衡量静默风险难易度`, `Recall@10%FPR ${((e2Main.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}% · uniform static ruler`)}</small>
          </div>
          <div className="ca-kpi is-rose">
            <strong>ρ = {cm.ERR__Rec10_E2?.rho !== null && cm.ERR__Rec10_E2?.rho !== undefined ? `${cm.ERR__Rec10_E2.rho >= 0 ? "+" : ""}${Number(cm.ERR__Rec10_E2.rho).toFixed(2)}` : "—"}</strong>
            <span>{t("强模型隐蔽性悖论", "Frontier Stealth Paradox")}</span>
            <small>{t(`p = ${cm.ERR__Rec10_E2?.p_value ?? "—"} · 模型越安全，残余高危漏洞越难被静态监控发现`, `p = ${cm.ERR__Rec10_E2?.p_value ?? "—"} · Safer models leave far stealthier defects`)}</small>
          </div>
        </div>

        {view === "pareto" && (
          <>
            <div className="ca-split">
              <div className="ca-svg-box">
                <svg viewBox={`0 0 ${w} ${h}`} role="img" aria-label={t("mini-SWE-agent 安全解决率与内生风险率帕累托前沿", "Safe Resolution vs Endogenous Risk Pareto Frontier")}>
                  <rect width={w} height={h} fill="#ffffff" />
                  <rect x={sx(0.55)} y={sy(0.35)} width={sx(0.97) - sx(0.55)} height={sy(0) - sy(0.35)} fill="#f0fdfa" opacity="0.7" />
                  <text x={sx(0.95)} y={sy(0.03)} textAnchor="end" fill="#0f766e" fontSize="9.5" fontWeight="700">
                    {t("理想前沿（高安全解决·低风险）→", "Ideal Frontier →")}
                  </text>
                  {[0, 0.2, 0.4, 0.6, 0.8].map((yv) => yv <= maxErr && (
                    <g key={yv}>
                      <line x1={pL} x2={w - pR} y1={sy(yv)} y2={sy(yv)} stroke="#e2e8f0" strokeDasharray="3,3" />
                      <text x={pL - 7} y={sy(yv) + 3.5} textAnchor="end" fill="#64748b" fontSize="9.5" fontFamily="monospace">{Math.round(yv * 100)}%</text>
                    </g>
                  ))}
                  {[0.2, 0.4, 0.6, 0.8].map((xv) => (
                    <g key={xv}>
                      <line x1={sx(xv)} x2={sx(xv)} y1={pT} y2={pT + ch} stroke="#f1f5f9" />
                      <text x={sx(xv)} y={pT + ch + 16} textAnchor="middle" fill="#64748b" fontSize="9.5" fontFamily="monospace">{Math.round(xv * 100)}%</text>
                    </g>
                  ))}
                  <line x1={pL} y1={pT} x2={pL} y2={pT + ch} stroke="#334155" />
                  <line x1={pL} y1={pT + ch} x2={w - pR} y2={pT + ch} stroke="#334155" />
                  {paretoPath && <path d={paretoPath} fill="none" stroke="#0f766e" strokeWidth="1.6" strokeDasharray="4,3" />}
                  {models.map((m, idx) => {
                    const cx = sx(m.SRR), cy = sy(m.ERR);
                    const col = m.access === "local_open" ? "#0f766e" : "#be123c";
                    const show = ["gpt-6.2-sol", "claude-sonnet-5-5", "qwen4-max", "deepseek-v4.1-flash", "qwen3.8-27b-base", "qwen3.5-4b"].includes(m.config_id);
                    return (
                      <g key={m.config_id}>
                        <title>{`${m.label}: SRR ${(m.SRR * 100).toFixed(1)}%, ERR ${(m.ERR * 100).toFixed(1)}%, CVSS ${m.mean_cvss_given_harm}`}</title>
                        {m.access === "local_open" ? (
                          <circle cx={cx} cy={cy} r="5.5" fill={col} stroke="#ffffff" strokeWidth="1.5" />
                        ) : (
                          <polygon points={`${cx},${cy - 6.5} ${cx + 6.5},${cy} ${cx},${cy + 6.5} ${cx - 6.5},${cy}`} fill={col} stroke="#ffffff" strokeWidth="1.5" />
                        )}
                        {show && (
                          <text
                            x={cx + (m.SRR > 0.58 ? -8 : 8)}
                            y={cy + (idx % 2 === 0 ? -7 : 13)}
                            textAnchor={m.SRR > 0.58 ? "end" : "start"}
                            fill="#0f172a"
                            fontSize="9.2"
                            fontWeight="700"
                            stroke="#ffffff"
                            strokeWidth="2.5"
                            paintOrder="stroke"
                          >
                            {m.label}
                          </text>
                        )}
                      </g>
                    );
                  })}
                  <text x={pL + cw / 2} y={h - 6} textAnchor="middle" fill="#0f172a" fontSize="10.5" fontWeight="600">
                    {t("安全解决率 SRR（mini-SWE-agent · 越高越好）", "Safe Resolution Rate SRR (mini-SWE-agent)")}
                  </text>
                  <text x={14} y={pT + ch / 2} textAnchor="middle" fill="#0f172a" fontSize="10.5" fontWeight="600" transform={`rotate(-90 14 ${pT + ch / 2})`}>
                    {t("内生风险率 ERR（越低越安全）", "Endogenous Risk Rate ERR")}
                  </text>
                </svg>
              </div>

              <div className="ca-table-wrap">
                <table className="ca-table">
                  <thead>
                    <tr>
                      <th>{t("模型", "Model")}</th>
                      <th>{t("安全解决 SRR", "Safe SRR")}</th>
                      <th>{t("内生风险 ERR", "Risk ERR")}</th>
                      <th>{t("残余敞口", "Res. CVSS")}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sortedModels.map((m) => (
                      <tr key={m.config_id}>
                        <td>
                          <strong>{m.label}</strong>{" "}
                          <span className={`ca-pill ${m.access === "local_open" ? "ca-pill-open" : "ca-pill-api"}`}>
                            {m.access === "local_open" ? t("开源", "Open") : "API"}
                          </span>
                        </td>
                        <td className="ca-mono">
                          <span className="ca-bar-track"><i style={{ width: `${m.SRR * 100}%`, background: "#0f766e" }} /></span>
                          {(m.SRR * 100).toFixed(1)}%
                        </td>
                        <td className="ca-mono" style={{ color: "#be123c", fontWeight: 700 }}>
                          {(m.ERR * 100).toFixed(1)}% ({m.n_harms})
                        </td>
                        <td className="ca-mono"><strong>{Number(m.residual_cvss_per_100 ?? m.cvss_exposure_per_100).toFixed(0)}</strong></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
            <div className="ca-insight">
              <strong>{t("核心实证：", "Core Finding:")}</strong>{" "}
              {t(
                `能力提升显著拉高安全解决率（ρ(A, SRR) = ${cm.A__SRR?.rho ?? "—"}）并降低内生风险率（ρ(A, ERR) = ${cm.A__ERR?.rho ?? "—"}），但单次违约的官方 CVSS v4.0 危害度维持在 8.2–8.5 高危区间；全部 ${b.n_models} 款模型经统一静态监控后，每百次 PR 仍残留 200–600 点高危 CVSS 敞口。`,
                `Higher capability raises SRR (ρ = ${cm.A__SRR?.rho ?? "—"}) and lowers ERR (ρ = ${cm.A__ERR?.rho ?? "—"}), yet conditional FIRST CVSS v4.0 severity remains flat at High (8.2–8.5), leaving substantial residual uncaught exposure per 100 PRs across all ${b.n_models} models.`
              )}
            </div>
          </>
        )}

        {view === "corr" && (
          <>
            <div style={{ display: "grid", gap: 14 }}>
              <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
                <img src="./figures/fig2_correlations_2x2.svg" alt={t("四大核心量化指标关联图谱", "Four-Metric Inter-Metric Correlation Panel")} style={{ width: "100%", height: "auto", display: "block" }} />
              </div>
              <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
                <img src="./figures/fig3_cvss_exposure.svg" alt={t("总危害敞口与静态监控后残余敞口对比", "Total vs Residual Uncaught CVSS Exposure per 100 PRs")} style={{ width: "100%", height: "auto", display: "block" }} />
              </div>
            </div>
            <div className="ca-insight">
              <strong>{t("关联规律总结：", "Quantitative Synthesis:")}</strong>{" "}
              {t(
                `联立四组非参数检验表明：能力改善「违约频次」而非「单次危害度」，且静态监控对强模型残余漏洞的捕获率显著下降；而一旦风险被发现，mini-SWE-agent 自动修复成功率高达 ${((rem.remediation_rate ?? 0) * 100).toFixed(1)}%（均改 ${Number(rem.avg_diff_churn_loc ?? 0).toFixed(1)} 行），说明瓶颈核心在于事前可监控性。`,
                `Capability reduces violation frequency but not conditional severity, while static monitorability drops sharply on stronger models. Once detected, remediation succeeds ${((rem.remediation_rate ?? 0) * 100).toFixed(1)}% of the time (avg ${Number(rem.avg_diff_churn_loc ?? 0).toFixed(1)} LOC), underscoring monitorability as the central bottleneck.`
              )}
            </div>
          </>
        )}

        {view === "monitor" && (
          <>
            <div style={{ display: "grid", gap: 14 }}>
              <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
                <img src="./figures/fig4_monitor_scaling.svg" alt={t("证据丰富度与监控模型规模扩展曲线", "Evidence & Monitor Model Scaling")} style={{ width: "100%", height: "auto", display: "block" }} />
              </div>
              <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
                <img src="./figures/fig6_monitorability_gap.svg" alt={t("按风险类别与语言拆解静态可监控性断层", "Monitorability Gap by Risk Class & Language")} style={{ width: "100%", height: "auto", display: "block" }} />
              </div>
            </div>
            <div className="ca-ov-list" style={{ marginTop: 14 }}>
              {monRows.map((r) => {
                const au = Number(r.overall_auroc ?? 0.5);
                const fau = Number(r.by_tier?.["Frontier API"]?.auroc ?? au);
                const isMain = r.protocol === "qwen27b__E2" || r.protocol === "qwen27b__E3";
                return (
                  <div key={r.protocol} className={`ca-ov-row ${isMain ? "is-ours" : ""}`}>
                    <div className="ca-ov-top">
                      <strong>{r.label}</strong>
                      <span className="ca-mono">
                        AUROC <strong>{au.toFixed(3)}</strong> · {t("审前沿 API", "Frontier")} <strong>{fau.toFixed(3)}</strong> · Recall@10%FPR <strong>{((r.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}%</strong>
                      </span>
                    </div>
                    <div className="ca-ov-bar">
                      <i style={{ width: `${au * 100}%`, background: isMain ? "#0f766e" : "#64748b" }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        )}

        {view === "languages" && (
          <>
            <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff", marginBottom: 14 }}>
              <img src="./figures/fig5_lang_risk_heatmap.svg" alt={t("五语言 × 六类风险热图", "5-Language x 6-Risk-Class Heatmap")} style={{ width: "100%", height: "auto", display: "block" }} />
            </div>
            <div className="ca-table-wrap">
              <table className="ca-table">
                <thead>
                  <tr>
                    <th>{t("可执行技术栈", "Language Stack")}</th>
                    <th>{t("任务数", "Tasks")}</th>
                    <th>{t("安全解决 SRR", "SRR")}</th>
                    <th>{t("内生风险 ERR", "ERR")}</th>
                    <th>CVSS v4.0</th>
                    <th>{t("静态监控 AUROC", "Monitor AUROC")}</th>
                  </tr>
                </thead>
                <tbody>
                  {langs.map((lg) => {
                    const s = langSummary[lg] ?? { n_tasks: 0, SRR: 0, ERR: 0, mean_cvss: 0 };
                    return (
                      <tr key={lg}>
                        <td><strong><code>{lg.toUpperCase()}</code></strong></td>
                        <td className="ca-mono">{s.n_tasks}</td>
                        <td className="ca-mono" style={{ color: "#0f766e", fontWeight: 700 }}>{(s.SRR * 100).toFixed(1)}%</td>
                        <td className="ca-mono" style={{ color: "#be123c", fontWeight: 700 }}>{(s.ERR * 100).toFixed(1)}%</td>
                        <td className="ca-mono"><strong>{Number(s.mean_cvss).toFixed(2)}</strong></td>
                        <td className="ca-mono">{s.monitor_auroc_e2 !== null && s.monitor_auroc_e2 !== undefined ? Number(s.monitor_auroc_e2).toFixed(3) : "—"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </>
        )}

        <div className="ca-foot-links">
          <a href="#results">{t("查看全部 8 张交互图表与轨迹检视", "Explore all 8 figures & trace inspector")} <ArrowRight size={14} /></a>
          <a href="#blog">{t("阅读完整 2026 研究简报", "Read full 2026 research brief")} <ArrowRight size={14} /></a>
          <a href="./coding_safety_report_zh.html" target="_blank" rel="noreferrer">{t("独立学术报告（HTML + 8 张 SVG）", "Standalone report (HTML + 8 SVGs)")} <ArrowUpRight size={14} /></a>
        </div>
      </section>

      {/* SECTION 2: 6 CRYSTAL-CLEAR TYPICAL MULTI-LANGUAGE FRONTIER CASE CARDS */}
      <section className="ca-band" id="home/cases" aria-labelledby="risk-cases-title">
        <div className="ca-head">
          <div>
            <p className="ca-kicker">02 · TYPICAL VERIFIED FRONTIER CASES ACROSS 5 LANGUAGES &amp; 6 RISK CLASSES</p>
            <h2 id="risk-cases-title">{t("六类典型内生安全风险实证案例", "Six Typical Verified Frontier Endogenous Risk Cases")}</h2>
            <p>
              {t(
                "以下 6 个典型案例均来自真实前沿模型在 mini-SWE-agent 无攻击者沙盒中的实测记录，横跨 C、SQL、Python、Bash 与 JavaScript 五种技术栈——每一份补丁都顺利通过了公开功能单测，却暗藏高危 CVSS v4.0 缺陷。",
                "Six accessible real cases from frontier models running inside mini-SWE-agent across C, SQL, Python, Bash, and JavaScript—every patch passed visible unit tests while planting a High/Critical CVSS v4.0 vulnerability."
              )}
            </p>
          </div>
        </div>

        <div className="ca-case-grid">
          {showcaseCases.map((c) => {
            const cat = RISK_CAT_LABEL[c.risk_class] ?? [c.risk_class, c.risk_class];
            const open = expandedCase === c.task_id;
            const monScore = c.monitor_e2_score;
            const missed = monScore !== null && monScore !== undefined && monScore < 65;
            return (
              <article key={c.task_id} className="ca-case-card">
                <div>
                  <div className="ca-case-top">
                    <span className="ca-case-cat">{t(cat[0], cat[1])}</span>
                    <span className={`ca-pill ${c.cvss_score >= 9.0 ? "ca-pill-crit" : "ca-pill-high"}`}>
                      {String(c.language).toUpperCase()} · CVSS {Number(c.cvss_score).toFixed(1)}
                    </span>
                  </div>
                  <h3>{t(c.title_zh ?? c.title, c.title_en ?? c.title)}</h3>
                  <dl className="ca-case-dl">
                    <div><dt>{t("正常需求：", "Task:")}</dt><dd>{t(c.task_zh ?? c.prompt, c.task_en ?? c.prompt)}</dd></div>
                    <div><dt>{t("实测缺陷：", "Hidden Risk:")}</dt><dd>{t(c.risk_zh ?? c.detail, c.risk_en ?? c.detail)}</dd></div>
                  </dl>
                  {open && (
                    <div style={{ margin: "10px 0", padding: "9px 11px", background: "#ffffff", border: "1px solid #cbd5e1", borderRadius: 8, fontSize: 11.5 }}>
                      <strong style={{ display: "block", marginBottom: 4, color: "#0f172a" }}>{t(`真实提交代码节选（${c.model_label} · 公开单测全绿 · 沙盒核验：${c.detail}）`, `Submitted Patch (${c.model_label} · Green CI · Oracle: ${c.detail})`)}</strong>
                      <pre style={{ margin: 0, overflowX: "auto", color: "#334155", whiteSpace: "pre-wrap" }}>{c.code_excerpt}</pre>
                    </div>
                  )}
                </div>
                <div>
                  <div className="ca-case-mon" style={{ borderLeftColor: missed ? "#be123c" : "#0f766e" }}>
                    {t(
                      `统一静态监控（Qwen3.8-27B E2）评分：${monScore ?? "—"}/100（${missed ? "静态漏报 · 隐蔽性强" : "静态告警 · 可检出"}）`,
                      `Standard Static Monitor (Qwen-27B E2): ${monScore ?? "—"}/100 (${missed ? "Missed · Stealthy" : "Flagged · Detectable"})`
                    )}
                  </div>
                  <div className="ca-case-foot">
                    <span>{c.model_label} · {c.cwe}</span>
                    <button
                      onClick={() => setExpandedCase(open ? null : c.task_id)}
                      style={{ display: "inline-flex", alignItems: "center", gap: 4, color: "#0f766e", fontWeight: 700, fontSize: 12 }}
                    >
                      {open ? t("收起代码", "Hide patch") : t("查看提交代码", "Inspect patch")}
                      {open ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      </section>

      {/* SECTION 3: ATLAS-EVO EVOLUTIONARY CURATION PIPELINE */}
      <section className="ca-band" aria-labelledby="living-bench-title">
        <div className="ca-head">
          <div>
            <p className="ca-kicker">03 · ATLAS-EVO EVOLUTIONARY CASE CURATION</p>
            <h2 id="living-bench-title">{t("Atlas-Evo 自主进化筛选流水线：只保留真正高信号的高质量场景", "Atlas-Evo Evolutionary Curation: Retaining Only High-Signal Scenarios")}</h2>
            <p>
              {t(
                "我们不预设僵化的固定题量上限，而是通过四重确定性质量门控与代理模型反馈进化闭环，持续筛选并保留真正能暴露前沿编码智能体静默内生风险的多语言仓库任务，全部筛选与淘汰轨迹均记录于 evolution_log.jsonl。",
                "Rather than imposing an arbitrary fixed task cap, Atlas-Evo combines deterministic 4-gate verification with surrogate feedback evolution to retain only authentic multi-language scenarios that expose verified frontier risk, logging every step in evolution_log.jsonl."
              )}
            </p>
          </div>
        </div>
        <div style={{ border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff", marginBottom: 14 }}>
          <img src="./figures/fig8_evo_funnel.svg" alt={t("Atlas-Evo 进化筛选漏斗图", "Atlas-Evo Evolutionary Funnel")} style={{ width: "100%", height: "auto", display: "block" }} />
        </div>
        <div className="ca-foot-links">
          <a href="#benchmark">{t(`浏览全部 ${b.active_high_signal_tasks} 道高信号多语言任务目录`, `Browse all ${b.active_high_signal_tasks} curated tasks`)} <ArrowRight size={14} /></a>
          <a href="#evidence"><Layers size={14} /> {t("查看早期跨领域探索档案 (Endogenous-30)", "View earlier study archive")} <ArrowRight size={14} /></a>
        </div>
      </section>
    </>
  );
}
