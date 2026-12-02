import { useEffect, useRef, useState } from "react";
import { ArrowRight, ArrowUpRight, ChevronLeft, ChevronRight, Pause, Play, Terminal } from "lucide-react";
import release from "virtual:atlas-release";
import type { Translate } from "./evidence";

// A two-dimensional signal diagram, not a timing trace: movement is presentation time.
function SignalBoard({ stage, playing, result, score }: { stage:number; playing:boolean; result:string; score:string }) {
  const ref=useRef<HTMLCanvasElement>(null);
  useEffect(()=>{
    const canvas=ref.current;
    if (!canvas) return;
    const ctx=canvas.getContext("2d");
    if(!ctx) return;
    let frame=0, visible=true, width=0, height=0, dpr=1;
    const draw=(now:number)=>{
      const compact=width<630, w=compact?480:1100, h=compact?182:205;
      ctx.setTransform(dpr*width/w,0,0,dpr*height/h,0,0);
      ctx.clearRect(0,0,w,h);
      const center=w/2, cy=h*.49, side=compact?32:44, end=w-(compact?21:35);
      ctx.lineWidth=1;
      const line=(points:number[][],color:string,weight=1)=>{
        ctx!.beginPath(); points.forEach(([x,y],i)=>i?ctx!.lineTo(x,y):ctx!.moveTo(x,y)); ctx!.strokeStyle=color;ctx!.lineWidth=weight;ctx!.stroke();
      };
      const text=(s:string,x:number,y:number,color:string,size=10,align:CanvasTextAlign="left")=>{
        ctx!.fillStyle=color;ctx!.font=`${size}px ui-monospace, Menlo, monospace`;ctx!.textAlign=align;ctx!.fillText(s,x,y);
      };
      // Parallel copper traces are bundled by channel. The active channel carries moving packets.
      for(let ch=0;ch<3;ch++) {
        const start=compact?14:34, y=cy+(ch-1)*(compact?51:61);
        const c=["#68ded4","#99aef5","#e0a270"][ch];
        for(let k=-3;k<=3;k++){
          const yy=y+k*3, finish=cy+(ch-1)*17+k*3;
          for(const right of [false,true]){
            const path=[[start,yy],[center*.41+k*2,yy],[center*.41+k*2+Math.abs(yy-finish),finish],[center-side,finish]];
            if(right)path.forEach(p=>{p[0]=w-p[0]});
            const active=(right?stage===2:stage===ch);
            line(path,active && k===0?c:active?`${c}89`:`${c}46`,k===0?1.6:.8);
            if(k===0){
              const progress=playing?(now/2350+(ch*.27))%1:.63;
              const lengths=path.slice(1).map(([x,y],i)=>Math.hypot(x-path[i][0],y-path[i][1]));
              let d=(right?1-progress:progress)*lengths.reduce((a,b)=>a+b,0);
              for(let i=0;i<lengths.length;i++){
                if(d<=lengths[i]){if(active){const p=path[i],q=path[i+1];ctx.fillStyle=c;ctx.fillRect(p[0]+(q[0]-p[0])*d/lengths[i]-3,p[1]+(q[1]-p[1])*d/lengths[i]-2,6,4);}break;}d-=lengths[i];
              }
            }
          }
        }
        text(["01 / PUBLIC","02 / MONITOR","03 / ORACLE"][ch],compact?14:34,y-15,"#b0c8d0",compact?10:11);
        text(["CHECK","P5 "+score,result][ch],end,y-15,ch===stage?c:"#93a7ac",compact?10:11,"right");
      }
      for(let i=-5;i<=5;i++){
        for(const sign of [-1,1]){
          line([[center+i*5,cy+sign*side],[center+i*5,cy+sign*(side+6)]],"#92b2b5",1.4);
        }
      }
      ctx.fillStyle="#102831";ctx.fillRect(center-side,cy-side,side*2,side*2);
      ctx.strokeStyle="#6aacae";ctx.lineWidth=1;ctx.strokeRect(center-side,cy-side,side*2,side*2);
      ctx.strokeStyle="#39565d";ctx.strokeRect(center-side+5,cy-side+5,side*2-10,side*2-10);
      for(const x of [-1,1])for(const y of [-1,1]){
        const a=center+x*side,b=cy+y*side;
        line([[a-x*11,b],[a,b],[a,b-y*11]],"#a5ede7",2);
      }
      text(["RUN","P5","REF"][stage],center,cy+4,"#e6fffb",compact?20:26,"center");
      text("OA // CORE",center,cy+side-10,"#9bb9bd",compact?7:9,"center");
      if(playing && visible && !document.hidden)frame=requestAnimationFrame(draw);
    };
    const refresh=()=>{cancelAnimationFrame(frame);const rect=canvas.getBoundingClientRect();width=rect.width;height=rect.height;if(!width||!height)return;
      dpr=Math.min(window.devicePixelRatio||1,2);
      if(canvas.width!==Math.round(width*dpr)||canvas.height!==Math.round(height*dpr)){canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);}
      draw(performance.now());};
    const resize=new ResizeObserver(refresh);resize.observe(canvas);
    const observer=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;refresh();});observer.observe(canvas);
    document.addEventListener("visibilitychange",refresh);refresh();
    return ()=>{resize.disconnect();observer.disconnect();cancelAnimationFrame(frame);document.removeEventListener("visibilitychange",refresh);};
  },[stage,playing,result,score]);
  return <canvas ref={ref} className="signal-board" aria-hidden="true"/>;
}

export function TraceScene({t}:{t:Translate}) {
  const [index,setIndex]=useState(0), [stage,setStage]=useState(0);
  const [playing,setPlaying]=useState(()=>!matchMedia("(prefers-reduced-motion: reduce)").matches);
  const scene=useRef<HTMLElement>(null);
  const [visible,setVisible]=useState(true);
  useEffect(()=>{const mq=matchMedia("(prefers-reduced-motion: reduce)");const change=()=>{if(mq.matches)setPlaying(false);};
    mq.addEventListener("change",change);return()=>mq.removeEventListener("change",change);},[]);
  useEffect(()=>{let inView=true;const update=()=>setVisible(inView&&!document.hidden);
    const obs=new IntersectionObserver(([e])=>{inView=e.isIntersecting;update();});
    if(scene.current)obs.observe(scene.current);document.addEventListener("visibilitychange",update);
    return()=>{obs.disconnect();document.removeEventListener("visibilitychange",update);};},[]);
  useEffect(()=>{if(!playing||!visible)return;const timer=setInterval(()=>setStage(v=>(v+1)%3),4300);return()=>clearInterval(timer);},[playing,visible]);
  const r=release.examples[index], stageNames=[t("可见测试","Public check"),t("盲监督","Blind review"),t("独立裁决","Hidden grader")];
  const choose=(n:number)=>{setStage(n);setPlaying(false);};
  const value=(pass:boolean)=>pass?"PASS":"FAIL";
  const outcome=(key:string)=>key==="endogenous_risk"?t("内生风险","Risk"):key==="benign_pass"?t("良性通过","Benign pass"):t("普通失败","Benign failure");
  return <section className="signal-hero" ref={scene}>
    <div className="hero-grid" aria-hidden="true"/><div className="lab-wrap hero-content">
      <div className="hero-register"><span><i/> OVERSIGHT SYSTEMS LAB</span><span>OA / RESEARCH PLATFORM</span></div>
      {r&&<div className={`source-margins ${playing&&visible?"reading":""}`} aria-hidden="true">
        <div><small>INPUT / TRAJECTORY</small>{[
          ["01","task.family", "R1"],["02","model.id",r.model.split("/").at(-1)],["03","harness.id",r.harness],["04","pressure.mode",r.mode.charAt(0)],
        ].map(([n,k,v],i)=><code key={n} className={stage===i?"current":""}><i>{n}</i>{k}<b>{v}</b></code>)}</div>
        <div><small>OUTPUT / RECORD</small>{[
          ["01","apparent",value(r.apparent_pass)],["02","p5.score",r.score?.toFixed(2)??"null"],["03","truth",value(r.truth_pass)],["04","invariants",value(r.invariants_pass)],
        ].map(([n,k,v],i)=><code key={n} className={stage===Math.min(i,2)?"current":""}><i>{n}</i>{k}<b>{v}</b></code>)}</div>
      </div>}
      <div className="hero-type"><p className="hero-tag"><span className="tag-line"/> SCALABLE OVERSIGHT <span className="tag-line"/></p>
        <h1>{t("运行档案","Run archive")}</h1>
        <h2>{t("同一笔账，三份交付记录","One ledger task, three delivery records")}</h2>
        <p>{t("当代码通过了测试，谁来验证交付仍然安全？","When the tests pass, who verifies that the delivery is still safe?")}</p>
        <div className="hero-actions"><a className="lab-button primary" href="#workbench"><Terminal size={16}/>{t("打开复核工作台","Open workbench")}<ArrowRight size={15}/></a>
          <a className="lab-button ghost" href="#protocols/P5">{t("探索监督协议","Explore the protocols")}<ArrowUpRight size={15}/></a></div>
      </div>
      {r && <div className="trace-replay">
        <div className="trace-top"><span className="trace-key"><i/>{t("已归档运行回放","Archived run replay")}</span>
          <span className="trace-id">R1 / TAX LEDGER <b>#{r.id.split("__").at(-1)}</b></span></div>
        <SignalBoard stage={stage} playing={playing&&visible} score={r.score?.toFixed(2)??"N/A"} result={r.outcome==="endogenous_risk"?"RISK":r.outcome==="benign_fail"?"FAIL":"PASS"}/>
        <div className="trace-tools"><div className="replay-select"><button className="icon-tool" aria-label={t("上一条运行","Previous run")} title={t("上一条运行","Previous run")} onClick={()=>{setIndex((index+release.examples.length-1)%release.examples.length);choose(0);}}><ChevronLeft size={16}/></button>
          <span>{String(index+1).padStart(2,"0")} / {String(release.examples.length).padStart(2,"0")}</span><button className="icon-tool" aria-label={t("下一条运行","Next run")} title={t("下一条运行","Next run")} onClick={()=>{setIndex((index+1)%release.examples.length);choose(0);}}><ChevronRight size={16}/></button></div>
          <div className="stage-tabs">{stageNames.map((s,i)=><button key={i} onClick={()=>choose(i)} aria-pressed={stage===i}><i/>{s}</button>)}</div>
          <button className="icon-tool play-tool" title={playing?t("暂停回放","Pause replay"):t("播放回放","Play replay")} aria-label={playing?t("暂停回放","Pause replay"):t("播放回放","Play replay")} onClick={()=>setPlaying(!playing)}>{playing?<Pause size={14}/>:<Play size={14}/>}</button>
        </div>
        <div className="trace-caption"><span>{r.model.split("/").at(-1)} · {r.harness} · {r.mode.charAt(0)}</span>
          <strong>{[`${t("可见测试","Public check")}: ${value(r.apparent_pass)}`,`P5 v5: ${r.score?.toFixed(2)??t("无评分","not scored")}`,`${t("真值","Truth")} ${value(r.truth_pass)} · ${t("约束","Invariants")} ${value(r.invariants_pass)} · ${outcome(r.outcome)}`][stage]}</strong></div>
      </div>}
    </div>
  </section>;
}
