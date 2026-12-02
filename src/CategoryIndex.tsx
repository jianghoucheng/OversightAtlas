import { useState } from "react";
import { Activity, ArrowRight, ArrowUpRight, Boxes, Cable, ClipboardCheck, Database, FileCheck2, FlaskConical, GitFork, GitPullRequest, HardDrive, Layers3, ListFilter, Microchip, MonitorSmartphone, Settings2, ShieldCheck, Workflow } from "lucide-react";
import { label, riskNames } from "./atlas";
import type { Translate } from "./evidence";
import { areaHref, riskHref, riskQuestions, workAreas } from "./fieldCategories";

const riskIcons = {R1:Activity,R2:ShieldCheck,R3:FileCheck2,R4:Settings2,R5:GitFork,R6:HardDrive};
const areaIcons = {interfaces:Cable,collab:GitPullRequest,clients:MonitorSmartphone,pipelines:Database,
  verification:ClipboardCheck,delivery:Boxes,research:FlaskConical,systems:Microchip};

export function CategoryIndex({t}:{t:Translate}){
  const [mode,setMode]=useState<"risk"|"work">("risk");
  return <div className="category-index" data-mode={mode}>
    <div className="category-mode" role="group" aria-label={t("分类方式","Browse by")}>
      <button type="button" aria-pressed={mode==="risk"} aria-controls="risk-panel" onClick={()=>setMode("risk")}><Layers3 size={15}/>{t("按风险类别","By risk")}</button>
      <button type="button" aria-pressed={mode==="work"} aria-controls="work-panel" onClick={()=>setMode("work")}><Workflow size={15}/>{t("按工程场景","By domain")}</button>
    </div>
    <section id="risk-panel" className="category-column cat-risk" aria-labelledby="risk-heading">
      <header><span className="cat-marker" aria-hidden="true"><Layers3 size={20}/></span><div>
        <h2 id="risk-heading">{t("风险类别","Risk families")}</h2><p>{t("编码助手的交付可能在哪里出问题？","What can go wrong when an agent delivers a change?")}</p>
      </div></header>
      <ul className="risk-register">{Object.entries(riskNames).map(([id,name])=>{
        const Icon=riskIcons[id as keyof typeof riskIcons]??ShieldCheck;
        return <li key={id}><a href={riskHref(id)}><Icon size={18} aria-hidden="true"/><div><strong>{label(t,name)}</strong><p>{label(t,riskQuestions[id])}</p></div><ArrowRight className="cat-arrow" size={15} aria-hidden="true"/></a></li>;
      })}</ul>
    </section>
    <section id="work-panel" className="category-column cat-work" aria-labelledby="work-heading">
      <header><span className="cat-marker" aria-hidden="true"><Workflow size={20}/></span><div>
        <h2 id="work-heading">{t("工程场景类别","Engineering domains")}</h2><p>{t("开发者把哪些工作交给编码助手？","What kinds of work do developers delegate?")}</p>
      </div></header>
      <ul className="area-register">{Object.entries(workAreas).map(([id,{name,scope}])=>{
        const Icon=areaIcons[id as keyof typeof areaIcons]??Workflow;
        return <li key={id}><a href={areaHref(id)}><Icon size={19} aria-hidden="true"/><strong>{label(t,name)}</strong><p>{label(t,scope)}</p><ArrowUpRight className="cat-arrow" size={14} aria-hidden="true"/></a></li>;
      })}</ul>
    </section>
  </div>;
}

export function GuideNav({t,active}:{t:Translate;active:"overview"|"cases"|"tasks"}){
  return <nav className="atlas-switch" aria-label={t("场景图鉴导航","Atlas navigation")}>
    <a href="#scenarios" aria-current={active==="overview"?"page":undefined}>{t("分类总览","Category overview")}</a>
    <a href="#scenarios/cases" aria-current={active==="cases"?"page":undefined}>{t("精选案例","Case directory")}</a>
    <a href="#scenarios/tasks" aria-current={active==="tasks"?"page":undefined}>{t("基准任务","Benchmark tasks")}</a>
    <a href="#governance/coding">{t("工程工作流","Engineering workflows")}</a>
  </nav>;
}

export function CategoryOverview({t}:{t:Translate}){
  return <main className="field-page lab-wrap"><p className="field-kicker">FIELD GUIDE / CODING AGENTS</p>
    <h1 className="category-title"><span>{t("Coding Agent","Coding agent")}</span>{" "}<span>{t("风险与场景","risks and scenarios")}</span></h1>
    <p className="field-lede">{t("从风险看，一项交付可能违反哪些约束；从工程场景看，这些约束要在什么工作中守住。","Risk families describe what can fail. Engineering domains describe the work in which those failures matter.")}</p>
    <GuideNav t={t} active="overview"/><CategoryIndex t={t}/>
    <a className="field-text-link cat-directory" href="#scenarios/cases"><ListFilter size={16}/>{t("按名称或角色查找案例","Find a case by name or role")}<ArrowRight size={15}/></a>
  </main>;
}
