import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { ArrowRight, ArrowUpRight, BookOpen, Download, FileText, Globe, Layers3, Menu, X } from "lucide-react";
import { evidencePages, pageOf, type EvidencePage } from "./routes";
import type { Translate } from "./evidence";
import { TraceScene } from "./TraceScene";
import { Protocols, Workbench } from "./StudyViews";
import { FieldHome, ScenarioAtlas } from "./FieldHome";
import { Connect } from "./Connect";
import "./styles/platform.css";
import "./styles/field.css";

const Library = lazy(() => import("./EvidenceLibrary"));
const Governance = lazy(() => import("./governance/Governance"));
const EndogenousAtlas2026 = lazy(() => import("./EndogenousAtlas2026"));
const nav = [
  ["endogenous", "内生安全图谱", "Endogenous Atlas"],
  ["scenarios", "风险与场景", "Field guide"], ["protocols", "监督方法", "Methods"],
  ["governance", "治理与验收", "Governance"],
  ["evidence", "研究证据", "Evidence"], ["workbench", "复核工作台", "Workbench"], ["resources", "开源资源", "Resources"],
] as const;

function Resources({t}:{t:Translate}) {
  return <main className="lab-wrap lab-page"><p className="lab-label">OPEN RESOURCES <span>/</span> V1.0</p>
    <h1 className="lab-title">{t("开放资源", "Open resources")}</h1>
    <p className="lab-intro">{t("研究定位、可复核的数据，以及能够离线运行的代码。", "Research notes, versioned evidence and code that runs offline.")}</p>
    <div className="resource-list">{[
      ["01","server-acceptance.md",t("服务器验收手册", "Server acceptance guide"),"Markdown · 中文","./resources/server-acceptance.md"],
      ["02","heldout_audit.py",t("留出复核工具源码", "Held-out audit source"),"Python · MIT","./resources/heldout_audit.py"],
      ["03","atlas_overview.json",t("发布快照摘要", "Aggregate snapshot"),"JSON","./data/oversight/atlas_overview.json"],
      ["04","research-position.md",t("研究对标与结论边界", "Landscape & claim limits"),"Markdown · 中文","./resources/research-position.md"],
      ["05","report_zh.html",t("独立实验简报", "Standalone experiment report"),"HTML · 中文","./report_zh.html"],
      ["06","LICENSE.txt",t("开源许可证", "Open-source license"),"MIT","./resources/LICENSE.txt"],
      ["07","refund_workflow.py",t("退款与财务交接示例","Returns and finance workflow"),"Python · MIT","./resources/refund_workflow.py"],
      ["08","integration.md",t("智能体工具接入指南","Tool integration guide"),"Markdown","./resources/integration.md"],
      ["09","governance-guide.md",t("业务场景扩展与试点验收","Workflow contribution and pilot acceptance"),"Markdown","./resources/governance-guide.md"],
      ["10","governance_audit.py",t("业务记录离线核查工具","Offline business record evaluator"),"Python · MIT","./resources/governance_audit.py"],
      ["11","governance-catalog.json",t("版本化业务规则目录","Versioned workflow controls"),"JSON","./resources/governance-catalog.json"],
    ].map(([n,file,title,format,url])=><a key={n} href={url} className="resource-row" download={file}>
      <small>{n}</small><span><strong>{title}</strong><code>{file}</code></span><small>{format}</small><Download size={17}/>
    </a>)}</div>
    {__OA_REPOSITORY__&&<p><a className="lab-link" href={__OA_REPOSITORY__} target="_blank" rel="noreferrer">{t("源代码与项目协作","Source code & contributions")}<ArrowUpRight size={15}/></a></p>}
    <p className="lab-label resource-cite">CITATION</p><p>OversightAtlas Contributors. <cite>OversightAtlas</cite>. v1.0.0, 2026. MIT.</p>
  </main>;
}

export default function App() {
  const [hash,setHash] = useState(location.hash);
  const [lang,setLang] = useState(() => { try { return localStorage.getItem("atlas-lang")==="en" ? "en":"zh"; } catch { return "zh"; } });
  const [menu,setMenu] = useState(false);
  const content = useRef<HTMLDivElement>(null);
  useEffect(()=>{
    const change=()=>{ setHash(location.hash); setMenu(false); window.scrollTo({top:0,behavior:"instant"}); content.current?.focus({preventScroll:true}); };
    window.addEventListener("hashchange",change); return ()=>window.removeEventListener("hashchange",change);
  },[]);
  useEffect(()=>{if(!menu)return;const close=(e:KeyboardEvent)=>{if(e.key==="Escape"){setMenu(false);document.querySelector<HTMLButtonElement>(".menu-tool")?.focus();}};document.addEventListener("keydown",close);return()=>document.removeEventListener("keydown",close);},[menu]);
  useEffect(()=>{ document.documentElement.lang=lang==="en"?"en":"zh-CN"; try{ localStorage.setItem("atlas-lang",lang); }catch{} },[lang]);
  const page = pageOf(hash), inLibrary = evidencePages.includes(page as EvidencePage);
  const t:Translate = (zh,en)=>lang==="en"?en:zh;
  useEffect(()=>{ const title=nav.find(([p])=>p===(inLibrary?"evidence":page))?.[lang==="en"?2:1]??(page==="connect"?t("接入智能体","Connect"):page==="replay"?t("运行回放","Run replay"):t("可信智能体的可扩展监督","Scalable oversight for trustworthy agents"));document.title=`${title} · OversightAtlas`; },[page,inLibrary,lang]);
  return <><header className="platform-head"><div className="lab-wrap head-inner">
    <a className="platform-brand" href="#home" aria-label="OversightAtlas"><span className="brand-glyph"><Layers3 size={22}/></span>Oversight<span>Atlas</span></a>
    <nav id="primary-nav" className={`platform-nav ${menu?"menu-open":""}`} aria-label={t("主导航","Primary navigation")}>
      {nav.map(([id,z,e])=><a key={id} href={`#${id}`} onClick={()=>setMenu(false)} aria-current={(inLibrary?id==="evidence":page===id)?"page":undefined}>{t(z,e)}</a>)}
      <a className="mobile-connect" href="#connect" onClick={()=>setMenu(false)}>{t("接入智能体","Connect an agent")}</a>
    </nav>
    <div className="head-tools"><button className="lang-tool" title={t("切换为英文","Switch to Chinese")} onClick={()=>setLang(lang==="en"?"zh":"en")}><Globe size={15}/>{t("EN","中文")}</button>
      <a className="head-launch" href="#connect" aria-current={page==="connect"?"page":undefined}>{t("接入智能体","Connect an agent")}<ArrowUpRight size={14}/></a>
      <button className="menu-tool" aria-label={t("主菜单","Main menu")} aria-controls="primary-nav" aria-expanded={menu} onClick={()=>setMenu(!menu)}>{menu?<X/>:<Menu/>}</button>
    </div></div></header>
    <div ref={content} tabIndex={-1} className="route-body">
      {inLibrary ? <Suspense fallback={<main className="lab-wrap lab-page" role="status">{t("正在打开证据库…","Opening evidence…")}</main>}><Library page={page as EvidencePage} t={t}/></Suspense> :
        page==="endogenous"?<Suspense fallback={<main className="lab-wrap lab-page" role="status">{t("正在打开 2026 内生安全图谱…","Opening 2026 Endogenous Atlas…")}</main>}><EndogenousAtlas2026 t={t}/></Suspense>:
        page==="governance"?<Suspense fallback={<main className="field-page lab-wrap" role="status">{t("正在打开业务治理…","Opening governance…")}</main>}><Governance hash={hash} t={t}/></Suspense>:page==="scenarios"?<ScenarioAtlas t={t} hash={hash}/>:page==="connect"?<Connect t={t} hash={hash}/>:page==="replay"?<main><TraceScene t={t}/></main>:page==="protocols"?<Protocols t={t} hash={hash}/> : page==="workbench"?<Workbench t={t}/> : page==="resources"?<Resources t={t}/> : <FieldHome t={t}/>}
    </div>
    <footer className="lab-footer"><div className="lab-wrap"><strong><Layers3 size={17}/> OversightAtlas</strong><span>Scalable Oversight · MIT</span><a href="#replay">{t("档案回放","Archive replay")}</a><a href="#resources"><BookOpen size={14}/>{t("资源","Resources")}</a><a href="./report_zh.html" target="_blank" rel="noreferrer"><FileText size={14}/>{t("实验简报","Report (中文)")}<ArrowRight size={13}/></a></div></footer>
  </>;
}
