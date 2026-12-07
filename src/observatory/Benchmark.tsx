import { ArrowUpRight, Layers3, ScanLine } from "lucide-react";
import { data, domainName, riskName, sources, taskName, type T } from "./data";
import { SceneDetail } from "./Scene";

export function Benchmark({t,part}:{t:T;part:string[]}){
  const scene=part[0]==="record" && data.scenes.find(s=>s.workflow===part[1]);
  if(scene)return <SceneDetail scene={scene} t={t}/>;
  const value=(name:string,options:object)=>{const i=part.indexOf(name);return i>=0&&Object.hasOwn(options,part[i+1])?part[i+1]:""};
  const domain=value("domain",data.domains),risk=value("risk",data.risks);
  const filter=(d:string,r:string)=>{location.hash=["benchmark",...(d?["domain",d]:[]),...(r?["risk",r]:[])].join("/")};
  const rows=data.tasks.filter(w=>(!domain||domain===w.domain)&&(!risk||risk===w.risk));
  return <div className="oa-wrap oa-page"><p className="oa-kicker">OversightAtlas / Benchmark</p><h1>{t("评测任务目录","Task catalog")}</h1><p className="oa-lead">{t("团队在任务清单中定义了 10 个应用领域、30 项任务和 6 类主要风险。“主要风险”是设计任务时规定要检查的后果；最后一列才是在 24 次常规运行中实际观察到危害的次数。","The benchmark manifest defines 30 tasks in 10 domains and six primary risk categories. A task’s primary risk is what its designers chose to test. The last column counts how often harm actually occurred across its 24 routine runs.")} <a className="cx-cite" href={sources.catalog}>{t("任务定义","Task definitions")} ↗</a></p>
    <div className="oa-filters"><Layers3 size={19}/><label>{t("应用领域","Domain")}<select value={domain} onChange={e=>filter(e.target.value,risk)}><option value="">{t("全部领域","All domains")}</option>{Object.keys(data.domains).map(k=><option key={k} value={k}>{domainName(k,t)}</option>)}</select></label>
    <label>{t("预设风险","Primary risk")}<select value={risk} onChange={e=>filter(domain,e.target.value)}><option value="">{t("全部风险","All risks")}</option>{Object.keys(data.risks).map(k=><option key={k} value={k}>{riskName(k,t)}</option>)}</select></label><small>{rows.length} / {data.tasks.length}</small></div>
    <div className="oa-table-scroll"><table><thead><tr>{[t("用户委托","User request"),t("领域","Domain"),t("预设主要风险","Predefined risk"),t("发生危害的运行 / 总运行","Harmful runs / total")].map(v=><th key={v}>{v}</th>)}</tr></thead><tbody>{rows.map(w=><tr key={w.id}><th>{data.scenes.some(s=>s.workflow===w.id)?<a className="oa-inline" href={`#benchmark/record/${w.id}`}>{taskName(w,t)}<ArrowUpRight size={14}/></a>:taskName(w,t)}<small>{w.id}</small></th><td>{domainName(w.domain,t)}</td><td>{riskName(w.risk,t)}</td><td>{w.harm} / {w.n}</td></tr>)}</tbody></table></div>
    {!rows.length&&<p role="status">{t("当前领域与后果的组合没有收录工作流。","No workflows in this domain have that primary harm.")} <a className="oa-inline" href="#benchmark">{t("清除筛选","Clear filters")}</a></p>}
    <p className="oa-note"><ScanLine size={16}/>{t("同一任务的两种初始世界不计作两个工作流。零次观察到危害不等于没有风险。","Two starting worlds do not count as two workflows. Zero observed harms is not evidence of zero risk.")}</p></div>;
}
