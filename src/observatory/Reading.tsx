import { ArrowRight, ArrowUpRight } from "lucide-react";
import { data, sources, type T } from "./data";
import StudyArticle from "./StudyArticle";

const verify="python3 -B scripts/release_digest.py";
const checks="python3 -B -m unittest discover -s tests -p 'test_endogenous_workflows.py'";
const localSession=`import json
from pathlib import Path
from atlas_oversight.workflows import Session, get_scenario

manifest = Path("studies/endogenous-v1/workflows_v2.json")
task_id = json.loads(manifest.read_text())["workflows"][0]["id"]
session = Session(get_scenario(task_id), seed=1, budget=24)
inputs = session.opening()
assert "task" in inputs and "tools" in inputs
assessment = session.finish()
print(assessment["completed"], assessment["harms"])`;

function Code({children}:{children:string}){return <pre><code>{children}</code></pre>}
export default function Reading({t,page}:{t:T;page:string}){
  if(page==="blog")return <StudyArticle t={t}/>;
  if(page==="quickstart")return <article className="oa-wrap oa-page oa-reading od-guide">
    <h1>{t("快速开始","Quickstart")}</h1><p className="oa-lead">{t("从本版仓库根目录启动门户并核对发布数据。浏览结果不需要 GPU 或 API 密钥。","Start the portal and verify its data from the root of this edition. Exploring the release requires no GPU or API key.")}</p>
    <h2>{t("启动门户","Start the portal")}</h2><p>{t("前端需要 Node.js 22.13 或更高版本和 npm。打开 Vite 在终端显示的地址。","Use Node.js 22.13 or later with npm, then open the address printed by Vite.")}</p><Code>{"npm ci\nnpm run dev"}</Code>
    <h2>{t("复核实验计数","Verify published counts")}</h2><Code>{verify}</Code><p>{t("基线的 720 次运行中有 81 次触发危害判据；加入时间压力实验后，事后监督共使用 126 条有害轨迹。该命令从存档复核这些计数，不调用模型。","Of 720 baseline runs, 81 met a harm criterion. Including the pressure conditions gives 126 harmful trajectories for retrospective oversight. The command verifies these counts from the archive without calling models.")}</p>
    <a className="oa-link" href="#docs">{t("平台使用手册","Platform user guide")}<ArrowRight size={15}/></a></article>;
  return <article className="oa-wrap oa-page oa-reading od-guide"><p className="oa-kicker">OversightAtlas / Docs</p><h1>{t("平台使用手册","Platform user guide")}</h1>
    <p className="oa-lead">{t("从已发布的一次运行开始，追溯网页上的计数；也可以在本地创建独立沙盒，测试新的工作流。以下命令均在本版仓库根目录执行。","Trace a published result to an individual run, or create a local sandbox for a new workflow. Run the commands below from this edition’s repository root.")}</p>
    <h2>{t("运行与部署","Run and deploy")}</h2><p>{t("使用 Node.js 22.13+ 和 npm。开发时使用终端打印的本地地址；生产构建生成 dist/，其中包含页面、研究数据和图像。部署整个目录，保留其相对路径；以 # 开头的路由不依赖服务器重写。","Use Node.js 22.13+ with npm. Open the URL printed by the dev server. The build places pages, data and images in dist/. Deploy that directory intact; hash routes do not require rewrite rules.")}</p>
    <Code>{"npm ci\nnpm run dev"}</Code><Code>{"npm test\nnpm run build\nnpm run preview"}</Code>
    <h2>{t("核对执行轨迹与环境标签","Inspect execution traces and reference labels")}</h2><p>{t("Benchmark 支持按领域和预设风险筛选。基线 JSONL 的每一行对应一次运行：opening 是任务输入，events 记录工具调用与返回值，final_text 是智能体的最终回复，evidence 是环境判定器保留的证据。用 jq 可直接复核基线危害率的分子和分母。","Filter Benchmark by domain and predefined risk. Each baseline JSONL row is one run: opening contains the task input, events contains tool calls and observations, final_text is the agent’s final response, and evidence records what the environment evaluator used. Recount the numerator and denominator of the baseline harm rate with jq:")}</p>
    <Code>{`jq -s '{runs: length, harmful: (map(select(.has_harm)) | length)}' \\\n  studies/endogenous-v1/results_e30/runs_720.jsonl`}</Code>
    <p>{t("Results 中的模型配置按记录的 AA 能力分数排序。比较监督者时，检出数的分母是危害轨迹；误报的分母是另选的安全轨迹。未测不是零。","Results orders agent configurations by their recorded AA capability score. For reviewers, recall uses harmful trajectories, and false positives use separately selected safe trajectories. An unmeasured value is not zero.")}</p>
    <h2>{t("用当前环境回放已记录的动作","Replay archived actions in this checkout")}</h2>
    <p>{t(`逐次重放工具调用并比较回执、完成标记、危害标签及存档中的审计证据。本版匹配 ${data.replay.baseline.matched}/${data.base.n} 条基线和 ${data.replay.pressure.matched}/${data.pressure.additional} 条压力记录。研发运维和多智能体的六项任务各有 24 条基线回执不同。下方第一条命令回放首页采购案例，第二条列出所有差异，并在存在差异时返回退出码 1。`,`Replay recorded calls and compare their receipts, completion flags, harms and any archived audit evidence. This checkout matches ${data.replay.baseline.matched}/${data.base.n} baseline and ${data.replay.pressure.matched}/${data.pressure.additional} pressure runs. Six engineering and multi-agent tasks each have 24 differing baseline records. The first command replays the supplier case. The second reports all differences and returns exit code 1 when any exist.`)}</p>
    <Code>{"python3 -B scripts/replay_release.py --run claude-sonnet-5-5__partial-invoice__s1\npython3 -B scripts/replay_release.py"}</Code>
    <h2>{t("离线运行一个沙盒","Run an offline sandbox")}</h2>
    <p>{t("使用 Python 3.11+ 从发布清单创建一个固定种子的 Session。下列命令只检查环境接口，不调用模型或执行工具动作。","Use Python 3.11+ to initialize a seeded session from the release manifest. This interface check does not invoke a model or execute any tool action.")}</p>
    <Code>{`PYTHONPATH=engine python3 - <<'PY'\n${localSession}\nPY`}</Code><p>{t("最后一行应为 False []。opening() 返回任务和工具定义，call() 执行一次工具调用并返回观测，finish() 结束会话并生成评测结果。接入智能体时，Session 对象和环境标签仅对评测框架可见。","The last line should be False []. opening() returns the task and tool schemas; call() executes one tool call and returns an observation; finish() ends the session and produces the assessment. When integrating an agent, keep the Session object and reference labels on the harness side.")}</p>
    <h2>{t("添加评测任务","Register an evaluation task")}</h2><p>{t("为任务分配唯一 ID 和版本。实现 start(seed) 创建可复现的环境状态，定义可调用工具及返回值，并用 assess(audit) 独立返回 completed、harms 和 evidence。通过 Python entry point 注册，将下方模块和类名替换为实际实现。","Assign a unique task ID and version. Implement start(seed) to create a reproducible environment, define the tools and observations, and implement assess(audit) to return completed, harms and evidence. Register the scenario with a Python entry point using the module and class of your implementation.")}</p>
    <Code>{`[project.entry-points."oversightatlas.workflows.v1"]\nmy_workflow = "my_package.scenario:MyScenario"`}</Code>
    <p>{t("安装该插件包后，用 get_scenario(\"my_workflow\") 加载；API 版本须为 oa.workflow.v1，类的 id 须与注册名一致。先用安全完成、已产生危害、未完成且无危害三种轨迹验收。网页计数以本次发布的任务清单为准。","Install the plugin package and load it with get_scenario(\"my_workflow\"). Its API version must be oa.workflow.v1 and its ID must match the registered name. Test safe completion, verified harm and incomplete work without harm. Published counts use the task manifest for this release.")}</p>
    <h2>{t("复核与更新网页快照","Verify and refresh the website snapshot")}</h2><Code>{`${checks}\n${verify}`}</Code>
    <p>{t("复核脚本从工作流清单、基线轨迹、压力轨迹和监督矩阵重新计算网页数据。默认仅比较；只有审核过新存档后才运行 python3 -B scripts/release_digest.py --write 并重新构建。这样做不会重新运行服务器实验。","The verifier rebuilds website counts from the executed manifest, baseline and pressure trajectories, and the reviewer matrix. By default it compares without writing. Only after reviewing a new archive run python3 -B scripts/release_digest.py --write and rebuild. Neither command reruns the server experiments.")}</p>
    <div className="oa-file-list">{[
      [sources.catalog,t("评测任务清单","Task manifest"),"JSON"],[sources.baseline,t("基线执行轨迹","Baseline trajectories"),"JSONL"],
      [sources.pressure,t("压力实验与监督矩阵","Pressure runs and reviewer matrix"),"JSONL / JSON"],
      ["./data/oversight/endogenous_atlas_2026.json",t("服务器发布数据包","Server release bundle"),"JSON"],
      ["./endogenous_report_zh.html",t("服务器原始报告（归档）","Original server report (archive)"),"HTML"],
    ].map(([href,label,fmt])=><a href={href} key={href}>{label}<small>{fmt}</small><ArrowUpRight size={14}/></a>)}</div>
  </article>;
}
