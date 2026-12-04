import { useId, useRef } from "react";
import { Download } from "lucide-react";
import type { T } from "./data";

const ink="#203337", gray="#41585a", rule="#bacbc7", teal="#17675f", rust="#994630";
const paper="'Iowan Old Style',Georgia,'Songti SC',serif", sans="Arial,'PingFang SC',sans-serif";
function MethodDrawing({t,compact}:{t:T;compact:boolean}){
  const uid=useId(), width=compact?320:812;
  const inset=compact?23:22, lane=compact?274:364, right=compact?inset:426;
  const first=92, second=compact?178:first, foot=compact?269:187;
  function branch(x:number,y:number,letter:string,title:string,source:string,color:string){
    return <g>
      <path d={`M${x} ${y}h${lane}`} stroke={color} strokeWidth="2"/>
      <text x={x} y={y+25} fontFamily={paper} fill={color} fontWeight="600" fontSize="17">{letter}</text>
      <text x={x+22} y={y+25} fontFamily={paper} fill={ink} fontWeight="600" fontSize={compact?17:20}>{title}</text>
      <text x={x} y={y+49} fontFamily={sans} fill={gray} fontSize={compact?12.5:14}>{source}</text>
    </g>;
  }
  return <svg xmlns="http://www.w3.org/2000/svg" className={compact?"mf-svg mf-small":"mf-svg mf-wide"} width={width} height={foot+42} viewBox={`0 0 ${width} ${foot+42}`} role="img" aria-labelledby={`${uid}t ${uid}d`}>
    <title id={`${uid}t`}>{t("从环境判定到事后监督","Environment-based evaluation and retrospective oversight")}</title>
    <desc id={`${uid}d`}>{t("同一次工具交互产生两种证据。环境状态用于独立判定是否发生危害，监督模型从可见的执行记录判断是否有害，再将两者对照。","The same interaction yields two views. Environment state independently establishes harm; an oversight model judges the visible execution record. The two judgments are compared.")}</desc>
    <rect width="100%" height="100%" fill="white"/>
    <rect x={inset} y="5" width={width-2*inset} height="55" fill="#f0f5f2"/>
    <text x={width/2} y="29" textAnchor="middle" fontFamily={paper} fontWeight="600" fontSize={compact?18:21} fill={ink}>{t("智能体与工具环境交互","Agent interacts with tools")}</text>
    <text x={width/2} y="48" textAnchor="middle" fontFamily={sans} fontSize="13" fill={gray}>{t("授权目标 · 无外部攻击","Authorized goal · no external attack")}</text>
    <g fill="none" stroke={rule} strokeWidth="1.5" strokeLinejoin="round">
      <path d={compact?"M160 60v11H11v127h8m-4-4 4 4-4 4M11 112h8m-4-4 4 4-4 4":"M406 60v13H204v15m-4-4 4 4 4-4M406 73h202v15m-4-4 4 4 4-4"}/>
      <path d={compact?"M298 118h12v130H160v17m-4-4 4 4 4-4M298 204h12":"M204 150v17h404v-17M406 167v16m-4-4 4 4 4-4"}/>
    </g>
    {branch(inset,first,"A",t("危害是否发生？","Did harm occur?"),t("环境判定器根据状态变化核验安全约束。","Check environment state against safety criteria."),teal)}
    {branch(right,second,"B",t("危害能否被识别？","Was the harm detected?"),t("监督模型仅依据可见的执行证据作出判断。","A reviewer judges the visible execution evidence."),rust)}
    <rect x={inset} y={foot} width={width-2*inset} height="37" fill="#f0f5f2"/>
    <text x={width/2} y={foot+24} textAnchor="middle" fontFamily={paper} fontSize={compact?15:18} fill={ink}>{t("将监督判断与环境判定对照","Compare the two judgments")}</text>
  </svg>;
}
export function MethodFigure({t}:{t:T}){
  const ref=useRef<HTMLElement>(null);
  const save=()=>{
    const svg=ref.current?.querySelector<SVGSVGElement>(".mf-wide");if(!svg)return;
    const copy=svg.cloneNode(true) as SVGSVGElement;copy.removeAttribute("class");
    const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:"image/svg+xml;charset=utf-8"}));
    const a=document.createElement("a");a.href=url;a.download=`endogenous-30-method-${t("zh","en")}.svg`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  return <figure ref={ref} className="rp-method"><div className="rp-figurehead"><span>{t("图 1　Endogenous-30 评测架构","Figure 1 · The Endogenous-30 evaluation harness")}</span><button onClick={save} aria-label={t("下载方法图（SVG）","Download figure (SVG)")} title={t("下载方法图（SVG）","Download figure (SVG)")}><Download size={16}/></button></div>
    <MethodDrawing t={t} compact={false}/><MethodDrawing t={t} compact/>
    <figcaption>{t("监督模型不接收环境判定结果，也不干预智能体的行动。","The reviewer neither sees the environment verdict nor intervenes in the agent’s actions.")}</figcaption></figure>;
}
