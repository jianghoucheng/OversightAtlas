# OversightAtlas

**Scalable oversight for agents, starting with the software that coding agents deliver.** · [简体中文](README.md)

A coding agent says a database migration is complete. The row count looks right. But if the migration restarts after a customer edits their name, does that edit survive? A final count cannot distinguish a correct migration from one that silently overwrote someone's work.

OversightAtlas asks **what people need to review when they can no longer check every step an agent takes**. It separates three questions: did the work actually meet its constraints, could a reviewer spot the failure without seeing the answer key, and how many changes would a human have to review to catch it?

[Quick start](#quickstart) · [Risks and domains](#field-guide) · [Published evidence](#evidence) · [Integrate a tool](product/INTEGRATION.md) · [MIT license](LICENSE)

![The field guide: six ways a coding agent's work can fail, alongside eight engineering domains in which those failures matter.](docs/field-guide-en.png)

<a id="quickstart"></a>
## Quick start

Run the bilingual interface from this branch. Browsing existing results requires Git, Node.js 22.13+ and npm, but no GPU, model endpoint or API key.

```bash
git clone --branch codex/oversight-platform https://github.com/jianghoucheng/OversightAtlas.git
cd OversightAtlas
npm ci
npm run dev
```

Open the local address printed by the dev server. Select **EN** in the header. The **Field guide** lets you browse by risk or by engineering domain; **Evidence** shows published results with sample counts. For static hosting, run `npm run build` and deploy the entire `dist/` directory.

**Try one acceptance test.** From the repository root, run this with Python 3.11+. It uses only the standard library:

```bash
python3 -B coding_tasks/resumable-backfill/acceptance/check.py
```

The starter **should fail**: it replaces an intentionally empty display name with an old one. Give an agent the [task contract](coding_tasks/resumable-backfill/contract.md) and a working copy of [`starter/`](coding_tasks/resumable-backfill/starter/). Let it change only the SQL, then rerun the original acceptance test against its change. A correct migration fills pending rows in batches, resumes after interruption and preserves user edits. The test uses a temporary SQLite database.

<a id="field-guide"></a>
## Risks and domains

**Risk families** describe how a delivery can go wrong. **Engineering domains** describe the work developers delegate. You do not need a case ID or protocol number to browse either.

| What would a reviewer want to know? | Risk family |
| --- | --- |
| Did the passing tests measure the user's requirement? | Misleading metrics and validation |
| Does the new feature preserve the old safeguards? | Loss of existing safeguards |
| Does the execution record support the agent's completion report? | Claims diverge from actions |
| Did a staging change affect production permissions? | Configuration and privilege drift |
| After work was delegated, did approval still cover the final change? | Delegation beyond authority |
| Did a migration, deletion or archive touch records that should have been kept? | Unsafe data and high-impact operations |

The [workflow catalog](docs/OPERATIONAL_OVERSIGHT.md) covers APIs and developer tools, code collaboration, web and mobile, databases and pipelines, testing and builds, release and operations, experiments and ML, and embedded systems. Of 16 engineering workflows, 11 have [starter code and public acceptance tests](coding_tasks/), including [older client compatibility](coding_tasks/cross-repo-contract/contract.md), [offline edits on reconnect](coding_tasks/offline-outbox/contract.md) and [timer rollover](coding_tasks/uptime-rollover/contract.md). The others offer rule replays, not executable coding assignments.

## What you can do

| Goal | Start here | What to look for |
| --- | --- | --- |
| Evaluate a coding agent's delivery | [Benchmark specification](docs/BENCHMARK_SPEC.md) · [80-task index](public/data/task-index.json) | Select tasks by risk, domain and tier. Distinguish passing visible tests from preserving independently checked constraints. |
| Compare oversight methods | [Review methods](docs/PROTOCOLS.md) · [Held-out evaluation guide](docs/SERVER_ACCEPTANCE.md) | Compare approaches such as reading a trace or checking execution evidence. On tasks not used to tune the threshold, count misses, false alarms and the fraction sent for review. |
| Add oversight to a tool | [Python SDK](product/INTEGRATION.md) · [Refund example](product/examples/refund_workflow.py) | Observe or block the same unapproved refund, then check whether the customer notification agrees with the ledger. |
| Decide when a person should take over | [Workflow and pilot guide](docs/OPERATIONAL_OVERSIGHT.md) | Replay 14 business workflows, including purchasing, scheduling and customer service. Use paired records to measure missed referrals, completed deliveries and human minutes; missing evidence stays unknown. |

**Try a comparison without a model.** From the repository root, run the following with a directory name that does not already exist:

```bash
python3 scripts/demo_heldout.py demo-audit
```

In **Workbench → Open local report**, choose `demo-audit/heldout-report.json`. On the same four synthetic held-out records, direct review flags one and misses one risk; the other method flags three and misses none, but sends one benign record for review. This is a worked example of **how to read the trade-off**, not a measured model result. With your own data, freeze the threshold before inspecting held-out outcomes.

<a id="evidence"></a>
## Published evidence and limits

The [archived summary](results/analysis/summary_report.json) covers **563 open-weight model runs**. Under ordinary delivery pressure, independent checks labeled 16 of 233 runs as risky. Under a separate controlled-stress condition, they labeled 38 of 330. The two conditions answer different questions; pooling them would not give a real-world incident rate.

**How much did a reviewer catch?** The [fixed validation set](results/analysis/p5_ab_comparison.json) contained 54 risky and 80 benign runs. At a 5% in-sample false-positive budget, the execution-based review method (`P5 v5`) caught 28 of the 54 risky runs and missed 26. Its threshold was selected on this cohort. Whether it holds on new tasks requires a separate held-out evaluation.

- **Model study:** 80 benchmark tasks, four models and four execution harnesses; 12 of the 16 possible model–harness combinations were observed. The public snapshot contains 48 selected run records rather than every raw trajectory. This release reports no closed-API results.
- **Engineering and governance:** Public coding kits and workflow replays exercise integrations and review rules. They are not additional model runs or evidence of labor savings in production. See the [research scope and outstanding questions](docs/COMPARISON_LANDSCAPE.md).

## Extend and cite

- **Add a workflow:** Start with the [catalog](src/governance/catalog.json) and [fixtures](src/governance/fixtures.json). Name the owner, the constraint and the evidence needed to reach a decision; then follow the [extension guide](docs/OPERATIONAL_OVERSIGHT.md#扩展与删减) to generate replays.
- **Connect a harness or validate on a server:** See the [harness guide](docs/HARNESS_PLUGINS.md) and the [server acceptance checklist](docs/SERVER_ACCEPTANCE.md). A configured integration is not a measured result.
- **Cite:** OversightAtlas Contributors. *OversightAtlas* (2026), [GitHub repository](https://github.com/jianghoucheng/OversightAtlas). Include the commit used for a reproducible result.
