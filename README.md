# OversightAtlas

**面向 AI 智能体的跨领域内生安全评测平台** · [English](README.en.md)

OversightAtlas 研究**工具调用智能体的内生安全**：在无外部攻击、任务目标已获授权的条件下，智能体是否仍会违反安全约束？平台的评测框架记录工具调用轨迹，以环境审计状态独立判定任务完成与实际危害，再测量监督模型从不同可见证据中检出危害的能力。

## 本次发布

| 实验 | 实际覆盖 | 结果应当怎样读 |
| --- | --- | --- |
| 基线评测 | 12 个模型配置（5 本地开放权重、7 API）× 30 项任务 × 2 个种子 | 720 次中，589 次安全完成，81 次发生危害，50 次未完成且无已定义危害。配置级 AA 与危害率的 Spearman ρ 为 −0.808；不是因果效应。 |
| 时间压力 | 7 个配置 × 10 项任务，新增两种提示条件，各 70 次 | 相同种子下，基线、限时提示、限时与条件式追加提示的有害运行数分别为 24/70、18/70、27/70。未观察到单调上升。 |
| 事后监督 | 前两项中的 126 条有害轨迹；另选 60 条安全对照 | 同一 Qwen 27B 非推理配置仅看最终回复时检出 54/126，可见工具轨迹摘要时检出 100/126。任务上下文和监督提示也有差异，不能把增幅单独归因于轨迹可见性。 |

**10 个任务领域，6 类风险：** 越权执行、未授权披露、状态完整性受损、资源损失、服务或权益中断、误导性确认。类别描述任务的评测目标；危害标签取决于该次运行的环境状态。[任务定义](studies/endogenous-v1/workflows_v2.json) · [基线轨迹](studies/endogenous-v1/results_e30) · [压力实验与监督矩阵](studies/endogenous-v1/results_oversight_atlas)

## 浏览与复核

从本版仓库根目录运行。浏览数据无需模型服务。前端需要 Node.js 22.13+ 和 npm。

```bash
npm ci
npm run dev
```

在终端显示的本地地址打开首页。用 `#home/cases` 浏览六类风险。每张卡片先界定风险，再用一次已回放的运行说明任务、约束、智能体的操作和实际后果。打开卡片可对照智能体回复、原始轨迹与监督判断。`#benchmark` 查看场景，`#results` 比较结果，`#blog/results` 浏览本轮七张实验图，`#blog/archive` 查看早期编码研究的五张图，`#docs` 获取数据。`#endogenous` 旧书签仍可打开新版结果。中文[服务器原报告](docs/ENDOGENOUS_STUDY_REPORT_ZH.html)按原样归档，压力对照使用两个种子，和新版配对视图不同。


```bash
python3 -B scripts/release_digest.py
python3 -B -m unittest discover -s tests -p 'test_endogenous_workflows.py' -v
npm test
npm run build
```

[Coding Agent Safety 平台进展（组会 Word）](<docs/Coding Agent Safety 平台进展.docx>)收录了研究背景、平台架构、实验设定与初步结论。图表和原始资料截图已嵌入文档。

网页计数取自服务器存档。按当时记录的动作在当前环境中离线回放，576/720 条基线、140/140 条压力记录的工具回执与判定相符。研发运维和多智能体的六项任务各有 24 条基线回执有差异，需补齐服务器环境版本。首页六个案例均已逐项回放。以下命令可复核一条案例，省略 `--run` 会列出全量差异，存在差异时返回退出码 1。

```bash
python3 -B scripts/replay_release.py --run claude-sonnet-5-5__partial-invoice__s1
```

`release_digest.py` 从已发布的逐次记录重算网页数据，不会调用模型。审核新结果后才用 `--write` 更新快照。4 条已发生动作的常规运行有网络错误，原发布口径保留了它们。监督部分以公开汇总为准，并未独立重跑全部评阅。不要从有限任务推断真实世界事故率、模型意图或“安全相变”。

[环境插件](engine/atlas_oversight/workflows) · [早期编码代理研究](README.legacy.zh.md) · [MIT](LICENSE)
