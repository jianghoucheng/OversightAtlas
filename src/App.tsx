import { lazy, Suspense, useEffect, useLayoutEffect, useRef, useState } from "react";
import { ArrowUpRight, BookOpen, ChevronRight, Globe, Menu, X } from "lucide-react";
import { pageOf } from "./routes";
import { Home } from "./observatory/Home";
import { Benchmark } from "./observatory/Benchmark";
import { data, repo, type T } from "./observatory/data";
import "./styles/observatory.css";

const Results=lazy(()=>import("./observatory/Results"));
const Reading=lazy(()=>import("./observatory/Reading"));
const CodingSafetyView=lazy(()=>import("./observatory/CodingSafetyView"));
const Legacy=lazy(()=>import("./LegacyApp"));
const nav=[["quickstart","快速开始","Quickstart"],["blog","研究简报","Research brief"],["coding","编码安全","Coding safety"],["benchmark","评测基准","Benchmark"],["results","实验结果","Results"],["docs","文档","Docs"]] as const;
const current=new Set(["home","coding","benchmark","results","endogenous","blog","quickstart","docs"]);

function Brand(){return <a className="oa-brand" href="#home" aria-label="OversightAtlas"><img src="./favicon.svg" width="30" height="28" alt=""/><b>Oversight<span>Atlas</span></b></a>}
export default function App(){
  const [hash,setHash]=useState(location.hash), [menu,setMenu]=useState(false);
  const [lang,setLang]=useState(()=>{try{const saved=localStorage.getItem("atlas-lang");if(saved==="zh"||saved==="en")return saved}catch{}return navigator.language.toLowerCase().startsWith("zh")?"zh":"en"});
  const main=useRef<HTMLElement>(null), toggle=useRef<HTMLButtonElement>(null);
  const t:T=(zh,en)=>lang==="zh"?zh:en;
  const page=pageOf(hash), tab=page==="endogenous"?"results":page, part=hash.split("/").slice(1);
  useEffect(()=>{const go=()=>{setHash(location.hash);setMenu(false)};window.addEventListener("hashchange",go);return()=>window.removeEventListener("hashchange",go)},[]);
  useLayoutEffect(()=>{
    window.scrollTo({top:0,behavior:"instant"});
    if(hash) main.current?.focus({preventScroll:true});
  },[hash]);
  useEffect(()=>{document.documentElement.lang=lang==="en"?"en":"zh-CN";try{localStorage.setItem("atlas-lang",lang)}catch{}},[lang]);
  useEffect(()=>{document.title=`${page==="home"?t("智能体内生安全研究","Endogenous agent safety"):nav.find(n=>n[0]===tab)?.[lang==="en"?2:1]??"Archive"} | OversightAtlas`},[page,lang,tab]);
  useEffect(()=>{if(!menu)return;const close=(e:KeyboardEvent)=>{if(e.key==="Escape"){setMenu(false);toggle.current?.focus()}};window.addEventListener("keydown",close);return()=>window.removeEventListener("keydown",close)},[menu]);
  if(!current.has(page))return <><a className="oa-archive-jump" href="#home">← OversightAtlas</a><Suspense fallback={<p>Loading…</p>}><Legacy/></Suspense></>;
  return <div className="oa-site"><a className="oa-skip" href="#oa-content" onClick={e=>{e.preventDefault();main.current?.focus()}}>{t("跳到正文","Skip to content")}</a>
    <header className="oa-header"><div className="oa-wrap oa-navline">
      <Brand/>
      <nav id="oa-nav" aria-label={t("主导航","Primary navigation")} className={menu?"is-open":""}>{nav.map(([id,z,e])=><a key={id} href={"#"+id} aria-current={tab===id?"page":undefined} onClick={()=>setMenu(false)}>{t(z,e)}</a>)}</nav>
      <div className="oa-tools"><button className="oa-lang" onClick={()=>setLang(lang==="zh"?"en":"zh")} title={t("Switch to English","切换为中文")}><Globe size={16}/>{t("EN","中文")}</button>
      <a className="oa-github" href={repo} target="_blank" rel="noreferrer" aria-label="GitHub" title="GitHub"><span>GitHub</span><ArrowUpRight size={15}/></a>
      <button className="oa-menu" ref={toggle} aria-label={t("菜单","Menu")} aria-expanded={menu} aria-controls="oa-nav" onClick={()=>setMenu(!menu)}>{menu?<X/>:<Menu/>}</button></div></div></header>
    <main ref={main} id="oa-content" tabIndex={-1}>
      <Suspense fallback={<div className="oa-wrap oa-page" role="status">{t("正在打开…","Loading…")}</div>}>
        {page==="home"?<Home t={t} section={part[0]} risk={part[1]}/>:page==="coding"?<CodingSafetyView t={t}/>:page==="benchmark"?<Benchmark t={t} part={part}/>:tab==="results"?<Results t={t} section={part[0]}/>:<Reading t={t} page={page}/>}
      </Suspense>
    </main>
    <footer className="oa-foot"><div className="oa-wrap"><Brand/><span>{data.date} · MIT</span><a href="#docs"><BookOpen size={15}/>{t("文档与数据","Docs & data")}</a><a href="#evidence">{t("早期研究档案","Earlier studies")}<ChevronRight size={15}/></a></div></footer>
  </div>;
}
