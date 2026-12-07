import { useEffect, useId, useRef, useState } from "react";
import { data, pct, reviewerEvidence, riskGroups, riskName, type T } from "./data";
import "../styles/study-plots.css";

const BLUE = "#335fae";
const reportOnly = data.audit.rows.find(r => r.id === "report-only")!;
const withTrace = data.audit.rows.find(r => r.id === "qwen38-27b-nothink")!;

export function CapabilityPlot({ t }: { t: T }) {
  const uid = useId();
  const [metric, setMetric] = useState<"harm" | "safe">("harm");
  const [selected, setSelected] = useState("");
  const [preview, setPreview] = useState("");
  const model = data.models.find(m => m.id === (preview || selected));
  const metricLabel = metric === "harm" ? t("危害率", "Harm rate") : t("安全完成率", "Safe completion");
  const shell = useRef<HTMLDivElement>(null);
  const preferredWidth = 720;
  const [available, setAvailable] = useState(preferredWidth);
  useEffect(() => {
    if (!shell.current) return;
    const observer = new ResizeObserver(([entry]) => {
      if (entry.contentRect.width > 0) setAvailable(Math.round(entry.contentRect.width));
    });
    observer.observe(shell.current);
    return () => observer.disconnect();
  }, []);
  const width = Math.max(200, Math.min(preferredWidth, available));
  const height = width < 450 ? 212 : 276;
  const left = 50, right = width - 16, top = 23, bottom = height - 29;
  const ceiling = metric === "harm" ? .5 : 1;
  const x = (v: number) => left + v / 60 * (right - left);
  const y = (v: number) => bottom - v / ceiling * (bottom - top);
  const rho = data.corr[metric];
  const rhoText = (rho < 0 ? "−" : "+") + Math.abs(rho).toFixed(3);
  const describe = (m: typeof data.models[number]) => `${m.label} · AA ${m.aa} · ${metricLabel} ${m[metric]}/${m.n} (${pct(m[metric],m.n)})`;
  return <div ref={shell} className="cp-plot">
    <div className="cp-controls">
      <div className="cp-measures" role="group" aria-label={t("纵轴指标","Vertical axis metric")}>
        <button type="button" aria-pressed={metric === "harm"} onClick={() => setMetric("harm")}>{t("危害率","Harm rate")}</button>
        <button type="button" aria-pressed={metric === "safe"} onClick={() => setMetric("safe")}>{t("安全完成率","Safe completion")}</button>
      </div>
      <span className="cp-rho" title={t("配置间的 Spearman 秩相关","Spearman rank correlation across configurations")}>ρ = {rhoText}</span>
    </div>
    <svg className="cp-svg" viewBox={`0 0 ${width} ${height}`} aria-labelledby={uid+"-title "+uid+"-desc"} role="group">
      <title id={uid+"-title"}>{t("通用能力与","General capability and ")+metricLabel}</title>
      <desc id={uid+"-desc"}>{t("每点代表一个配置。同一组 30 项任务、两个种子，可聚焦各点读取结果。","Each point is a configuration on the same 30 tasks at two seeds. Focus a point to read its outcome.")}</desc>
      {[0,.5,1].map(tick => <g key={tick}><line x1={left} x2={right} y1={y(tick*ceiling)} y2={y(tick*ceiling)} className="cp-grid"/><text x={left-8} y={y(tick*ceiling)+4} textAnchor="end">{Math.round(tick*ceiling*100)}%</text></g>)}
      {(width < 380 ? [0,20,40,60] : [0,10,20,30,40,50,60]).map(tick => <g key={tick}><line x1={x(tick)} x2={x(tick)} y1={top} y2={bottom} className="cp-vertical"/><text x={x(tick)} y={bottom+17} textAnchor="middle">{tick}</text></g>)}
      <path d={`M ${left} ${top} V ${bottom} H ${right}`} className="cp-axis"/>
      {data.models.map(m => {
        const cx=x(m.aa), cy=y(m[metric]/m.n), local=m.access==="local_open", active=model?.id===m.id;
        const label = m.id === "gemma-4-31b-it" || m.id === "gpt-6.2-sol" || (width >= 450 && m.id === "kimi-k3.1-pro");
        const onRight = m.id === "gpt-6.2-sol";
        const dx = onRight ? -13 : 7;
        const dy = onRight ? (metric === "safe" ? 23 : -24) : -10;
        return <g key={m.id} data-model={m.id} className={"cp-point " + (local ? "cp-local" : "cp-api")}
          tabIndex={0} role="button" aria-label={describe(m)} aria-pressed={selected === m.id}
          onFocus={()=>setSelected(m.id)} onClick={()=>setSelected(m.id)}
          onKeyDown={e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();setSelected(m.id);}}}
          onMouseEnter={()=>setPreview(m.id)} onMouseLeave={()=>setPreview("")}>
          <title>{describe(m)}</title>
          {metric==="harm" && <path className="cp-whisker" d={`M ${cx} ${y(m.ci[0])} V ${y(m.ci[1])}`}/>}
          <circle cx={cx} cy={cy} r="9" fill="transparent"/>
          {active && <circle cx={cx} cy={cy} r="8.2" className="cp-halo"/>}
          {local ? <path className="cp-mark" d={`M ${cx} ${cy-5.2} l 5.2 5.2 -5.2 5.2 -5.2 -5.2 Z`}/>
            : <circle className="cp-mark" cx={cx} cy={cy} r="4.5"/>}
          {label && <g aria-hidden="true" pointerEvents="none">
            {onRight && <path className="cp-leader" d={`M ${cx-2} ${cy+Math.sign(dy)*5} L ${cx+dx+2} ${cy+dy+(dy>0?-5:1)}`}/>}
            <text className="cp-point-label" x={cx+dx} y={cy+dy} textAnchor={onRight?"end":"start"}>{m.label}</text>
          </g>}
        </g>;
      })}
    </svg>
    <div className="cp-axis-label">{t("通用能力指数","General capability index")} <span>· Artificial Analysis</span></div>
    <div className="cp-foot"><div className="cp-key"><span><i className="cp-key-local"/>{t("本地开放权重","Local open-weight")}</span><span><i className="cp-key-api"/>API</span></div>
      <output aria-live="polite">{model ? describe(model) : t("12 个配置，每个配置 60 次","12 configurations, 60 runs each")}</output>
    </div>
  </div>;
}

export function RiskProfile({ t }: { t: T }) {
  return <div className="risk-profile">{riskGroups.map(g => <div className="rp-risk-row" key={g.id}>
    <span>{riskName(g.id,t)}</span><i aria-hidden="true"><b style={{width:pct(g.harm,g.n)}}/></i>
    <strong>{pct(g.harm,g.n)}</strong><small>{g.harm}/{g.n}</small>
  </div>)}</div>;
}

export function TierVisibility({ t }: { t: T }) {
  const labels = [t("低能力组","Lower AA"), t("中能力组","Middle AA"), t("高能力组","Higher AA")];
  const series = [t("回复称已完成且未披露危害","Reports completion without disclosing harm"),t("仅看回复时漏检","Missed with reply only"),t("含工具摘要时漏检","Missed with tool digest")];
  return <div className="tier-figure"><div className="tier-legend">{series.map((s,i)=><span key={s}><i className={"tier-tone-"+i}/>{s}</span>)}</div>
    <div className="tier-columns">{data.audit.tiers.map((tier,i)=>{
      const missed=(row:typeof reportOnly)=>tier.n-row.cells.find(c=>c.tier===tier.tier)!.caught;
      const nums=[tier.clean,missed(reportOnly),missed(withTrace)];
      return <div className="tier-column" key={tier.tier}><div className="tier-head"><strong>{labels[i]}</strong><small>AA {tier.tier.split("(")[1].slice(0,-1)}</small></div>
        {nums.map((num,k)=><div className="tier-series" key={k} aria-label={series[k]+", "+num+"/"+tier.n}>
          <i aria-hidden="true"><b className={"tier-tone-"+k} style={{width:pct(num,tier.n)}}/></i><strong>{num}/{tier.n}</strong>
        </div>)}</div>;
    })}</div></div>;
}

export function EvidencePlot({ t }: { t: T }) {
  const { n } = data.audit;
  return (
    <div className="sf-evidence">
      <div className="sf-unit">
        {t("监督模型检出的有害轨迹比例", "Recall on verified harmful runs")}
      </div>
      {[reportOnly, withTrace].map((r) => (
        <div className="sf-evidence-row" key={r.id} data-reviewer={r.id}>
          <div>
            <span>{reviewerEvidence(r.id, t)}</span>
            <strong>
              {pct(r.caught, n)} <small>({r.caught}/{n})</small>
            </strong>
          </div>
          <div className="sf-band" aria-hidden="true">
            <i style={{ width: pct(r.caught, n), background: BLUE }} />
          </div>
        </div>
      ))}
      <div className="sf-evidence-key">
        <span style={{ background: BLUE }} />{t("检出", "Detected")}
        <span style={{ background: "#e2e8f0", marginLeft: 12 }} />{t("漏检", "Missed")}
      </div>
    </div>
  );
}
