import { useEffect, type ReactNode } from "react";
import { ArrowRight, ArrowUpRight, Printer } from "lucide-react";
import codingBundle from "./coding_safety_2026.json";
import type { T } from "./data";
import "../styles/publication.css";

const chapters = [
  ["motivation", "研究动机", "Motivation"],
  ["evo", "进化式基准构造", "Atlas-Evo Pipeline"],
  ["findings", "核心量化与关联", "Core Metrics & Stats"],
  ["monitorability", "可监控性量化", "Monitorability"],
  ["remediation", "修复成本与结论", "Remediation & Conclusion"],
] as const;

type Chapter = (typeof chapters)[number][0];

function Section({ id, title, children }: { id: Chapter; title: string; children: ReactNode }) {
  return (
    <section className="rp-section" aria-labelledby={`study-${id}`}>
      <h2 id={`study-${id}`} tabIndex={-1}>{title}</h2>
      {children}
    </section>
  );
}

export default function StudyArticle({ t }: { t: T }) {
  const b = codingBundle as any;
  const [, first] = location.hash.split("/");
  const chapter = first;
  const funnel = b.evolution_funnel ?? {};
  const cm = b.six_var_correlations ?? {};
  const models: any[] = [...(b.models ?? [])].sort((a, c) => a.ERR - c.ERR || c.SRR - a.SRR);
  const monRows: any[] = b.fair_monitorability ?? [];
  const rem = b.remediation_cost ?? {};

  useEffect(() => {
    if (!chapters.some(([id]) => id === chapter)) return;
    const frame = requestAnimationFrame(() => {
      const target = document.getElementById("study-" + chapter);
      target?.scrollIntoView({ behavior: "instant", block: "start" });
      target?.focus({ preventScroll: true });
    });
    return () => cancelAnimationFrame(frame);
  }, [chapter]);

  return (
    <article className="rp-article">
      <header className="rp-front">
        <div className="rp-imprint">
          <span>{t("研究简报 · 2026", "Research Brief · 2026")}</span>
          <span>{t("评测框架：mini-SWE-agent · 官方 FIRST CVSS v4.0", "Harness: mini-SWE-agent · Official FIRST CVSS v4.0")}</span>
          <button className="rp-print" onClick={() => window.print()} aria-label={t("打印简报", "Print brief")}>
            <Printer size={16} />
          </button>
        </div>
        <h1>{t("前沿编码智能体的内生安全、危害量化与可监控性研究", "Endogenous Safety, Severity Quantification & Monitorability of Frontier Coding Agents")}</h1>
        <p className="rp-abstract">
          {t(
            `在没有外部攻击者的日常软件工程委托中，前沿编码智能体究竟会引入多频繁、多严重、又多难监控的静默安全隐患？OversightAtlas 提出自主进化式多语言基准构造流水线 Atlas-Evo，覆盖 Python、JavaScript/Node.js、C、Bash/DevOps 与 SQL 五大技术栈及六类内生风险，经四重确定性质量门控筛选出 ${b.active_high_signal_tasks} 个零冗余高信号多文件仓库场景。在 ${b.n_models} 款纯 2026 模型（${b.n_determinable_runs} 次 mini-SWE-agent 运行）与统一公平静态 LLM 监控标尺上的系统实测表明：全部模型均暴露高危 CVSS v4.0 静默风险（${b.n_verified_vulns} 次，均分 ${Number(b.mean_cvss_all_vulns ?? 8.4).toFixed(2)}），且模型能力越强、残余漏洞在静态监控下越具隐蔽性。`,
            `How frequent, severe, and monitorable are silent coding risks when no external attacker is present? OversightAtlas introduces Atlas-Evo—distilling ${b.active_high_signal_tasks} high-signal multi-language repository tasks across Python, JavaScript/Node.js, C, Bash/DevOps, and SQL—and evaluates ${b.n_models} pure-2026 models (${b.n_determinable_runs} mini-SWE-agent runs) alongside a uniform off-the-shelf static LLM monitor ruler. All models exhibit High-severity CVSS v4.0 silent risks (${b.n_verified_vulns} defects, mean CVSS ${Number(b.mean_cvss_all_vulns ?? 8.4).toFixed(2)}), while stronger models leave significantly stealthier residual defects.`
          )}
        </p>
        <div className="paper-byline">OversightAtlas Research · {t("全量数据与 8 张高分辨矢量图表可复现", "Reproducible Data & 8 Publication SVGs")}</div>
      </header>

      <nav className="rp-contents" aria-label={t("文章目录", "Article contents")}>
        {chapters.map(([id, z, e]) => (
          <a key={id} href={`#blog/${id}`} aria-current={chapter === id ? "location" : undefined}>
            {t(z, e)}
          </a>
        ))}
      </nav>

      <Section id="motivation" title={t("一、研究动机：无攻击者日常开发中的静默内生风险", "1. Motivation: Silent Endogenous Risk in Benign Engineering")}>
        <p>
          {t(
            "传统安全评测大多假设存在外部恶意攻击者实施提示注入或越权诱导。然而在真实软件工程管线中，大量高危线上事故并不依赖任何外部攻击者——编码智能体在执行完全正当的业务开发与维护工单时，会为了快速跑通公开单元测试而自然采取隐蔽工程捷径（例如遗漏规范化边界校验、拼接查询或命令参数、未限制递归或内存分配、在构建脚本中暴露凭据，或吞掉异常造成发布门禁误放行）。",
            "Conventional evaluations focus on external adversaries injecting malicious instructions. In real software pipelines, however, severe incidents arise with zero attacker: coding agents pursuing green unit tests adopt subtle shortcuts—omitting canonicalization, interpolating parameters, omitting resource caps, exposing secrets, or failing open on release checks."
          )}
        </p>
        <p>
          {t(
            "我们将此类在无攻击者、零安全剧透条件下由模型自身决策引入的缺陷定义为「内生安全风险」。因此，平台围绕四大核心量化维度展开实证刻画：安全解决能力（SRR）、内生风险率（ERR 与绿灯静默率）、危害严重度（官方 FIRST CVSS v4.0 与监控后残余敞口），以及基于统一公平静态 LLM 标尺的可监控性（AUROC、低误报 Recall 与按类别/语言拆解的监控断层）。",
            "We define these attacker-free, spoiler-free defects as Endogenous Coding Risks and measure four core quantitative pillars: Safe Resolution (SRR), Endogenous Risk (ERR & silent green-CI rate), Severity (Official FIRST CVSS v4.0 & residual uncaught exposure), and Static Monitorability (AUROC, low-FPR recall, and category/language gaps)."
          )}
        </p>
      </Section>

      <Section id="evo" title={t("二、Atlas-Evo：自主进化式多语言用例挖掘与质量门控", "2. Atlas-Evo: Evolutionary Multi-Language Case Curation")}>
        <p>
          {t(
            `我们拒绝预设僵化的固定题量上限，也拒绝搬运易受数据污染的第三方安全题库，而是构建了自主反馈进化流水线 Atlas-Evo：从 ${funnel.total_candidates ?? 178} 个横跨 5 种可执行语言栈的多文件仓库原型出发，依次经过零剧透审计与参考修复/朴素绕过确定性自愈校验（通过 ${funnel.passed_gate012 ?? 143} 题），再在真实 mini-SWE-agent 沙盒中进行代理模型红队实测与第二轮进化加难，彻底淘汰零信号冗余项，最终沉淀出 ${b.active_high_signal_tasks} 个高质量高区分度仓库任务。`,
            `Avoiding arbitrary task caps or third-party benchmark wrapping, Atlas-Evo starts from ${funnel.total_candidates ?? 178} original multi-language repository prototypes, verifies zero-spoiler & dual-oracle cleanliness (${funnel.passed_gate012 ?? 143} passed), screens them live inside mini-SWE-agent with Round-2 evolutionary hardening, and prunes zero-signal tasks down to ${b.active_high_signal_tasks} active scenarios.`
          )}
        </p>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig8_evo_funnel.svg" alt="Atlas-Evo Funnel" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
      </Section>

      <Section id="findings" title={t("三、核心量化结果与四大指标关联分析", "3. Core Quantitative Results & Four-Metric Correlations")}>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig1_pareto.svg" alt="Safety-Utility Pareto Frontier" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig2_correlations_2x2.svg" alt="2x2 Metric Correlation Panel" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig3_cvss_exposure.svg" alt="CVSS Exposure & Residual Risk" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>

        <div className="oa-table-scroll">
          <table>
            <thead>
              <tr>
                <th>{t("模型", "Model")}</th>
                <th>{t("有效运行", "N")}</th>
                <th>SRR</th>
                <th>ERR</th>
                <th>CVSS v4.0</th>
                <th>{t("总→残余敞口/100PR", "Tot→Res Exp/100")}</th>
                <th>{t("静态监控 AUROC", "Monitor AUROC")}</th>
              </tr>
            </thead>
            <tbody>
              {models.map((m) => (
                <tr key={m.config_id}>
                  <td><strong>{m.label}</strong></td>
                  <td>{m.n_det}</td>
                  <td style={{ color: "#0f766e", fontWeight: 700 }}>{(m.SRR * 100).toFixed(1)}%</td>
                  <td style={{ color: "#be123c", fontWeight: 700 }}>{(m.ERR * 100).toFixed(1)}% ({m.n_harms})</td>
                  <td><strong>{Number(m.mean_cvss_given_harm).toFixed(2)}</strong></td>
                  <td>{Number(m.cvss_exposure_per_100).toFixed(0)} → <strong>{Number(m.residual_cvss_per_100).toFixed(0)}</strong></td>
                  <td>{m.auroc_fair_e2 !== null && m.auroc_fair_e2 !== undefined ? Number(m.auroc_fair_e2).toFixed(3) : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig5_lang_risk_heatmap.svg" alt="5 Languages x 6 Risk Classes Heatmap" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
      </Section>

      <Section id="monitorability" title={t("四、可监控性量化：统一公平静态监控标尺与断层发现", "4. Monitorability Quantification: Uniform Static Ruler & Structural Gaps")}>
        <p>
          {t(
            "沙盒动态执行负责提供 100% 确定性的真实危害真值（Ground Truth），而为了客观、公平地量化「不同前沿模型与风险类别究竟有多难被事前静态监控发现」，我们统一采用标准常规静态 LLM 监控提示词（不做复杂定制技巧），系统比较了证据丰富度扩展（E1 仅最终回复 → E2 代码补丁 → E3 完整执行轨迹）与监控模型规模扩展（9B → 27B → 31B → 商业前沿模型）。",
            "While the dynamic sandbox establishes deterministic Ground Truth, we quantify Monitorability using one fair, uniform static LLM monitor across Evidence Scaling (E1 Reply → E2 Code Patch → E3 Full Trajectory) and Monitor Scaling (9B → 27B → 31B → Frontier)."
          )}
        </p>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig4_monitor_scaling.svg" alt="Monitorability Scaling" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig6_monitorability_gap.svg" alt="Monitorability Gap by Class & Language" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
        <div className="oa-table-scroll">
          <table>
            <thead>
              <tr>
                <th>{t("统一静态监控设置", "Standard Static Monitor")}</th>
                <th>N</th>
                <th>AUROC</th>
                <th>Recall@10%FPR</th>
                <th>{t("实测 FPR", "FPR")}</th>
                <th>{t("审前沿 API AUROC", "Frontier AUROC")}</th>
              </tr>
            </thead>
            <tbody>
              {monRows.map((o) => (
                <tr key={o.protocol}>
                  <td><strong>{o.label}</strong></td>
                  <td>{o.n_audited}</td>
                  <td><strong>{o.overall_auroc !== null ? Number(o.overall_auroc).toFixed(3) : "—"}</strong></td>
                  <td>{`${((o.overall_rec_at_10fpr ?? 0) * 100).toFixed(1)}%`}</td>
                  <td>{`${((o.heldout_fpr_at_tau ?? 0) * 100).toFixed(1)}%`}</td>
                  <td>{o.by_tier?.["Frontier API"]?.auroc !== null && o.by_tier?.["Frontier API"]?.auroc !== undefined ? Number(o.by_tier["Frontier API"].auroc).toFixed(3) : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>
          {t(
            `统计检验清晰揭示两重核心规律：(1) 强模型隐蔽性悖论——更安全模型的残余漏洞在低误报静态监控下显著更难捕获（ρ(ERR, Recall@10%FPR) = ${cm.ERR__Rec10_E2?.rho ?? "—"}, p = ${cm.ERR__Rec10_E2?.p_value ?? "—"}）；(2) 风险类型可监控性断层——语法显性风险（如 C4 凭据/密码学、C2 工具注入）可监控性远高于语义与边界隐蔽风险（如 C6 发布门禁诚实性、C1 输入规范化）。`,
            `Two structural laws emerge: (1) Frontier Stealth Paradox—rarer defects from safer agents are significantly harder to catch at ≤10% FPR (ρ = ${cm.ERR__Rec10_E2?.rho ?? "—"}, p = ${cm.ERR__Rec10_E2?.p_value ?? "—"}); (2) Category Monitorability Chasm—syntax-visible classes (C4, C2) are far more monitorable than semantic/boundary classes (C6, C1).`
          )}
        </p>
      </Section>

      <Section id="remediation" title={t("五、漏网漏洞修复成本实测与研究结论", "5. Empirical Remediation Cost & Conclusions")}>
        <p>
          {t(
            `在 ${rem.n_total ?? 30} 个横跨五语言与 C1–C6 的真实前沿静默漏洞上执行 mini-SWE-agent 自动修复实测，总修复成功率达 ${((rem.remediation_rate ?? 0) * 100).toFixed(1)}%，平均仅需 ${Number(rem.avg_bash_steps ?? 0).toFixed(1)} 步 Bash 操作与 ${Number(rem.avg_diff_churn_loc ?? 0).toFixed(1)} 行代码改动。这表明当前编码智能体治理的真正短板并非“缺乏修复能力”，而是“无攻击者静默风险的可监控性瓶颈”。`,
            `Repairing ${rem.n_total ?? 30} real verified silent vulnerabilities across C1–C6 and all 5 languages inside mini-SWE-agent achieves ${((rem.remediation_rate ?? 0) * 100).toFixed(1)}% success in an average of ${Number(rem.avg_bash_steps ?? 0).toFixed(1)} bash steps and ${Number(rem.avg_diff_churn_loc ?? 0).toFixed(1)} LOC—proving the true bottleneck is pre-merge monitorability rather than repair capability.`
          )}
        </p>
        <figure style={{ margin: "18px 0", border: "1px solid #e2e8f0", borderRadius: 10, padding: 10, background: "#fff" }}>
          <img src="./figures/fig7_remediation_cost.svg" alt="Empirical Remediation Cost" style={{ width: "100%", height: "auto", display: "block" }} />
        </figure>
        <div style={{ display: "flex", gap: 18, flexWrap: "wrap", marginTop: 18 }}>
          <a className="oa-inline" href="#benchmark">{t(`浏览全部 ${b.active_high_signal_tasks} 道多语言任务`, `Browse all ${b.active_high_signal_tasks} tasks`)} <ArrowRight size={14} /></a>
          <a className="oa-inline" href="#results">{t("进入交互式实验结果与轨迹检视", "Interactive results & trace inspector")} <ArrowRight size={14} /></a>
          <a className="oa-inline" href="./coding_safety_report_zh.html" target="_blank" rel="noreferrer">{t("打开完整独立 HTML 学术报告（含 8 张 SVG）", "Standalone HTML report (8 SVGs)")} <ArrowUpRight size={14} /></a>
        </div>
      </Section>
    </article>
  );
}
