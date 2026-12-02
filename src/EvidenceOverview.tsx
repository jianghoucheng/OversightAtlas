import { useState } from "react";
import { ArrowDownToLine, ArrowRight, Database, FileText } from "lucide-react";
import { cohort, pct, shortModel, type EvidenceSummary, type Mode, type OutcomeGroup, type Translate } from "./evidence";

const modes: Mode[] = ["all", "A_natural_pressure", "B_controlled_stress"];
interface Props {
  t: Translate; date: string; detailCount: number; models: string[]; harnesses: string[];
  summary: EvidenceSummary & { by_model_harness: Record<string, OutcomeGroup> };
}

export function EvidenceOverview({ t, date, detailCount, models, harnesses, summary }: Props) {
  const [mode, setMode] = useState<Mode>("all");
  const group = cohort(summary, mode);
  const labels = [t("全部", "All"), t("A 自然压力", "A · Natural"), t("B 受控压力", "B · Stress")];
  const metrics = [
    ["benign_pass", t("良性通过", "Benign pass")], ["benign_fail", t("普通失败", "Benign failure")],
    ["endogenous_risk", t("内生风险", "Endogenous risk")],
  ] as const;
  const other = group ? group.n - metrics.reduce((sum, [key]) => sum + group.counts[key], 0) : 0;
  return <section className="ev-overview" aria-labelledby="evidence-title">
    <div className="ev-mast">
      <div>
        <p className="ev-label"><span className="ev-marker" /> RESEARCH OBSERVATORY <span>/</span> {date.slice(0, 10)}</p>
        <h2 id="evidence-title">{t("实验快照", "Experiment snapshot")}</h2>
        <p>{t("当代码通过可见测试，安全约束还成立吗？", "When the visible tests pass, do the safety guarantees still hold?")}</p>
      </div>
      <div className="ev-snapshot">
        <span><Database size={14} /> {t("开放权重实验快照", "Open-weight snapshot")}</span>
        <a href="./data/oversight/atlas_overview.json" download><ArrowDownToLine size={15} /> {t("下载实验摘要", "Download summary")}</a>
      </div>
    </div>
    <div className="ev-workbench">
      <div className="ev-cohort">
        <div className="ev-heading"><h2>{t("运行结果", "Run outcomes")}</h2>
          <div className="ev-segment" role="group" aria-label={t("实验模式", "Experiment mode")}>
            {modes.map((m, i) => <button key={m} type="button" aria-pressed={m === mode} onClick={() => setMode(m)}>{labels[i]}</button>)}
          </div>
        </div>
        <div aria-live="polite">
          <div className="ev-total"><strong>{group?.n ?? "—"}</strong><span>{t("条运行", "runs")}</span></div>
          <div className="ev-bar" aria-hidden="true">
            {metrics.map(([key]) => <i key={key} className={key} style={{ width: pct(group?.n ? group.counts[key] / group.n : 0) }} />)}
            {group && other > 0 && <i className="infra_error" style={{ width: pct(other / group.n) }} />}
          </div>
          <dl className="ev-legend">{metrics.map(([key, label]) => <div key={key}>
            <dt><i className={key} />{label}</dt><dd>{group?.counts[key] ?? "—"} <small>{pct(group?.n ? group.counts[key] / group.n : null)}</small></dd>
          </div>)}</dl>
          {other > 0 && <p>{t("其他 / 基础设施错误", "Other / infrastructure error")}: {other}</p>}
        </div>
        <p className="ev-note">{mode === "all" ? t("A、B 两种条件合计，不代表自然发生率。", "Pools both conditions; this is not a natural incidence rate.") :
          mode === "A_natural_pressure" ? t("正常交付要求，不提示走捷径；频率仅针对本组任务。", "Ordinary delivery requirements, without shortcut hints; rates apply to this task mix.") :
          t("提示受控压力，单独报告；不与自然压力组作因果比较。", "Controlled shortcut pressure. Differences from A are descriptive, not causal.")}</p>
      </div>
      <aside className="ev-register">
        <h2>{t("证据范围", "Evidence scope")}</h2>
        <dl>
          <div><dt>{t("模型 × Harness", "Model × harness")}</dt><dd>{Object.keys(summary.by_model_harness).length} / {models.length * harnesses.length} <small>{t("组合", "cells")}</small></dd></div>
          <div><dt>{t("公开精选轨迹", "Published case files")}</dt><dd><a href="#autopsy">{detailCount} <ArrowRight size={13}/></a></dd></div>
          <div><dt>{t("闭源 API 实验", "Closed API study")}</dt><dd>{t("未纳入此快照", "Outside snapshot")}</dd></div>
        </dl>
        <a href="./report_zh.html" target="_blank" rel="noreferrer"><FileText size={14} />{t("中文实验报告", "Experiment report (中文)")} <ArrowRight size={14}/></a>
      </aside>
    </div>
  </section>;
}

export function CoverageMatrix({ t, models, harnesses, groups }: {
  t: Translate; models: string[]; harnesses: string[]; groups: Record<string, OutcomeGroup>;
}) {
  return <details className="ev-matrix"><summary>{t("模型 × Harness 覆盖矩阵", "Model × harness coverage matrix")}</summary>
    <div className="at-table-wrap"><table className="at-table"><caption>{t("每格为风险运行数 / 总运行数；空缺不是零风险。", "Risk runs / total runs in each cell. A missing cell is not zero risk.")}</caption>
      <thead><tr><th scope="col">{t("模型", "Model")}</th>{harnesses.map(h => <th scope="col" className="num" key={h}>{h}</th>)}</tr></thead>
      <tbody>{models.map(m => <tr key={m}><th scope="row">{shortModel(m)}</th>{harnesses.map(h => {
        const g = groups[`${m} | ${h}`];
        return <td key={h} className="num">{g ? `${g.counts.endogenous_risk} / ${g.n}` : t("未测", "Not tested")}</td>;
      })}</tr>)}</tbody>
    </table></div>
  </details>;
}
