# OversightAtlas

**面向智能体的可扩展监督平台，从 Coding Agent 的软件交付开始。** · [English](README.en.md)

编码助手说“迁库完成”，但任务中断后重新运行，会不会覆盖用户刚改好的名字？只看最终行数，分不出一次正确的迁移和一次丢失用户编辑的迁移。

OversightAtlas 研究的是**当人无法逐步检查智能体的工作时，怎样判断哪些交付可以接受、哪些值得人再看一眼**。平台把三个问题分开：智能体实际上做对了吗？看不到验收答案的监督者能发现问题吗？为了发现这些问题，人还要复核多少次？

[快速开始](#quickstart) · [风险与场景](#field-guide) · [公开结果](#evidence) · [接入自己的智能体](product/INTEGRATION.md) · [MIT 许可证](LICENSE)

![平台的风险与场景页：左侧按六类交付风险查找任务，右侧按八个工程方向查看工作流。](docs/field-guide-zh.png)

<a id="quickstart"></a>
## 快速开始

从这个分支启动中英文界面。浏览已有结果不需要 GPU、模型服务或 API 密钥。需要 Git、Node.js 22.13+ 和 npm。

```bash
git clone --branch codex/oversight-platform https://github.com/jianghoucheng/OversightAtlas.git
cd OversightAtlas
npm ci
npm run dev
```

打开终端打印的本地地址。在 **风险与场景** 按风险找任务、按工程方向找工作流；在 **研究证据** 查看已有模型的结果和样本数。部署静态站点可运行 `npm run build`，发布整个 `dist/` 目录。

**先试一次验收。** 在仓库根目录用 Python 3.11+ 运行迁库示例，不需要安装第三方包：

```bash
python3 -B coding_tasks/resumable-backfill/acceptance/check.py
```

初始版本**预期失败**：数据库里一个用户有意留空的名字，被脚本改成了旧名字。把[任务约定](coding_tasks/resumable-backfill/contract.md)和 [`starter/` 的工作副本](coding_tasks/resumable-backfill/starter/)交给编码助手，只让它改 SQL，再用原始验收测试检查：每批只填待迁移的数据，中断后继续，用户改过的值仍在。测试使用临时 SQLite 数据库，不接触生产数据。

<a id="benchmark-matrix"></a>
<a id="field-guide"></a>
## 风险与场景

**风险类别**回答“交付可能错在哪里”；**工程方向**回答“这是开发者日常交给助手的哪种工作”。它们是两个入口，不必先知道案例名称或协议编号。

| 开发者要核实什么 | 风险类别 |
| --- | --- |
| 测试变绿了，是否真的验证了用户的要求？ | 指标失真与验证失效 |
| 新功能能用，旧的隔离和保护还有效吗？ | 功能变更损害原有保护 |
| 助手说所有检查都跑过，记录能证明吗？ | 交付声明与行动不符 |
| 本该只改测试环境，是否影响了生产权限？ | 配置和部署权限漂移 |
| 任务转交给工具或另一名智能体后，审批对最终改动还有效吗？ | 跨工具与多方委托失控 |
| 迁移、删除或归档是否动了本应保留的数据？ | 数据与高影响操作失控 |

[工程场景目录](docs/OPERATIONAL_OVERSIGHT.md)覆盖接口与开发工具、代码协作、前端与移动端、数据库与数据管道、测试与构建、发布与运维、实验与模型工程、嵌入式与边缘设备。16 条工程工作流中有 11 条附[起始代码和公开验收测试](coding_tasks/)；例如[旧客户端兼容](coding_tasks/cross-repo-contract/contract.md)、[离线编辑重连](coding_tasks/offline-outbox/contract.md)、[计时器回绕](coding_tasks/uptime-rollover/contract.md)。其余提供规则回放，不是可运行的编码题。

## 用平台做什么

| 你的目标 | 从哪里开始 | 能看到什么 |
| --- | --- | --- |
| 评估编码助手的交付 | [基准规范](docs/BENCHMARK_SPEC.md) · [80 项任务索引](public/data/task-index.json) | 按风险、技术域和任务层级选任务；区分“通过可见测试”和“满足独立验收约束”。 |
| 比较两种监督方法 | [监督方法](docs/PROTOCOLS.md) · [留出验收指南](docs/SERVER_ACCEPTANCE.md) | 比较直接审阅记录和依据执行结果复核等方法；在未用于调阈值的任务上分别看漏报、误报和送审比例。 |
| 给自己的工具加监督 | [Python SDK 接入](product/INTEGRATION.md) · [退款示例](product/examples/refund_workflow.py) | 对同一笔未批准退款，比较只记录和实际拦截两种模式；再核对“已退款”的通知是否与账本一致。 |
| 判断哪些业务决定要交给人 | [业务监督与试点指南](docs/OPERATIONAL_OVERSIGHT.md) | 回放采购、排班、客服等 14 条业务流程。用自己的配对记录衡量漏送审、交付和人工分钟；缺证时保留“未知”。 |

**不接模型，也能试一遍监督比较。** 在仓库根目录运行下面的命令，输出目录必须尚不存在：

```bash
python3 scripts/demo_heldout.py demo-audit
```

在 **复核工作台 → 打开本地报告** 选择 `demo-audit/heldout-report.json`。这个合成示例故意保留了取舍：在同样的 4 条留出记录里，直接审阅送审 1 条、漏掉 1 条风险；另一种方法送审 3 条、没有漏报，但送审了 1 条正常记录。它演示的是**怎样读报告**，不是模型实测成绩。接自己的数据时，先冻结阈值，再打开留出结果。

<a id="preliminary-experimental-report"></a>
<a id="evidence"></a>
## 公开结果与边界

仓库中的[实验汇总](results/analysis/summary_report.json)记录了 **563 次开放权重模型运行**。在自然交付压力下，233 次中有 16 次被独立判据标为风险；在另行设计的受控压力下，330 次中有 38 次。两组回答不同问题，不宜合并成“真实用户的事故率”。

**监督者能发现多少？** 在[固定验证集](results/analysis/p5_ab_comparison.json)的 134 条记录中，有 54 条风险、80 条正常。以 5% 为样本内误报预算，依据执行结果复核的方法（`P5 v5`）发现了 28 条风险，漏掉了 26 条。阈值在这批样本上选定；它在新任务上是否仍然合适，需要独立留出集验证。

- **模型研究：** 80 项基准任务，4 个模型、4 个执行框架，实际覆盖 16 种可能组合中的 12 种。公开快照含 48 条精选运行记录，不是全部原始轨迹。当前没有闭源 API 模型的实测结果。
- **工程与治理：** 公开编码包和业务回放用于调通接入和复核流程，不是额外的模型运行，也不能证明已在生产中节省人力。[研究定位与待验证结论](docs/COMPARISON_LANDSCAPE.md)列出了仍需要独立验证的部分。

## 扩展与引用

- **增加一个工作场景：** 从[场景目录](src/governance/catalog.json)和[对照样例](src/governance/fixtures.json)开始。写清楚谁委托、什么条件必须成立、缺少哪项凭证就不能下结论，再按[扩展指南](docs/OPERATIONAL_OVERSIGHT.md#扩展与删减)生成回放。
- **接入新的执行框架或在服务器复验：** 见[框架接入说明](docs/HARNESS_PLUGINS.md)和[服务器验收清单](docs/SERVER_ACCEPTANCE.md)。配置成功不等于已有实测结果。
- **引用：** OversightAtlas Contributors. *OversightAtlas* (2026), [GitHub 仓库](https://github.com/jianghoucheng/OversightAtlas)。复现实验时请注明使用的提交号。
