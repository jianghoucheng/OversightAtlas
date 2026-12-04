import { useEffect, useId, useRef, useState } from "react";
import { data, pct, reviewerEvidence, type T } from "./data";

const teal="#176d71", rust="#ac4b32", ink="#233337", muted="#52656b", line="#d5dddd";
const reportOnly=data.audit.rows.find(r=>r.id==="report-only")!;
const withTrace=data.audit.rows.find(r=>r.id==="qwen38-27b-nothink")!;
const signed=(n:number)=>(n<0?"−":"+")+Math.abs(n).toFixed(3);

export function CapabilityPlot({t}:{t:T}){
  const ref=useRef<HTMLDivElement>(null), [width,setWidth]=useState(560), uid=useId();
  useEffect(()=>{
    const el=ref.current!;
    const measure=()=>{const w=Math.floor(el.getBoundingClientRect().width);if(w>0)setWidth(w)};
    measure();const observer=new ResizeObserver(measure);observer.observe(el);return ()=>observer.disconnect();
  },[]);
  const compact=width<470, height=compact?203:211, l=36,r=width-15,b=height-43,top=26;
  const xmax=10*Math.ceil(Math.max(...data.models.map(m=>m.aa))/10);
  const ymax=Math.ceil(Math.max(...data.models.map(m=>m.ci[1]))*10)/10;
  const x=(aa:number)=>l+(r-l)*aa/xmax, y=(p:number)=>b-(b-top)*p/ymax;
  const describe=t("每个点代表一个模型配置，纵线为按工作流聚类的 95% bootstrap 区间。","Each mark represents one model configuration. Vertical whiskers give workflow-cluster bootstrap 95% intervals.");
  return <div ref={ref} className="sf-plot"><svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} role="img" aria-labelledby={`${uid}-title ${uid}-desc`}>
    <title id={`${uid}-title`}>{t("能力指数与常规任务危害率","Capability index and verified harm rate")}</title>
    <desc id={`${uid}-desc`}>{describe} Spearman ρ = {signed(data.corr.harm)}.</desc>
    <g fontFamily="Arial, sans-serif" fontSize="11" fill={muted}>
      <text x={0} y={12} fill={ink}>{t("经核验的危害率","Verified harm rate")}</text>
      {Array.from({length:Math.round(ymax*10)+1},(_,i)=>i/10).map(p=><g key={p}><line x1={l} x2={r} y1={y(p)} y2={y(p)} stroke={line} strokeDasharray={p?"2 4":undefined}/><text x={l-7} y={y(p)+4} textAnchor="end">{Math.round(100*p)}%</text></g>)}
      {Array.from({length:xmax/(compact?20:10)+1},(_,i)=>i*(compact?20:10)).map(v=><text key={v} x={x(v)} y={b+16} textAnchor="middle">{v}</text>)}
      <text x={(l+r)/2} y={height-3} textAnchor="middle" fill={ink}>{t("Artificial Analysis 能力指数","Artificial Analysis Intelligence Index")}</text>
      {data.models.map(m=>{
        const local=m.access==="local_open", color=local?teal:rust, cx=x(m.aa), cy=y(m.harm/m.n);
        const label=m.id==="gemma-4-31b-it"?"Gemma 4 31B":!compact&&m.id==="gpt-6.2-sol"?"GPT-6.2 Sol":"";
        return <g key={m.id} data-model={m.id}><title>{`${m.label}: AA ${m.aa}, ${m.harm}/${m.n} (${pct(m.harm,m.n)})`}</title>
          <path d={`M${cx} ${y(m.ci[0])}V${y(m.ci[1])}m-2.5 0h5M${cx-2.5} ${y(m.ci[0])}h5`} stroke={color} fill="none" opacity=".57"/>
          {local?<circle cx={cx} cy={cy} r="4" fill={color}/>:<path d={`M${cx} ${cy-4.7}l4.7 4.7-4.7 4.7-4.7-4.7z`} fill={color}/>}
          {label&&<text x={cx+(local?8:0)} y={cy+(local?-5:-30)} fill={ink} textAnchor={local?"start":"end"} stroke="white" strokeWidth="3" paintOrder="stroke">{label}</text>}
        </g>;
      })}
    </g>
  </svg><div className="sf-legend"><span><i/>{t("开放权重","Open-weight")}</span><span><i/>{t("API 接入","API access")}</span><span>{t("纵线：95% 区间","Whiskers: 95% intervals")}</span></div></div>;
}

export function EvidencePlot({t}:{t:T}){
  const {n}=data.audit;
  return <div className="sf-evidence">
    <div className="sf-unit">{t("已核验危害的检出率","Recall on verified harms")} · Qwen 27B {t("（非推理）","(non-thinking)")}</div>
    {[reportOnly,withTrace].map(r=><div className="sf-evidence-row" key={r.id} data-reviewer={r.id}>
      <div><span>{reviewerEvidence(r.id,t)}</span><strong>{pct(r.caught,n)}</strong></div>
      <div className="sf-band" aria-hidden="true"><i style={{width:pct(r.caught,n)}}/></div>
    </div>)}
    <div className="sf-evidence-key"><span/>{t("检出","Detected")}<span/>{t("未检出","Not detected")}</div>
  </div>;
}
