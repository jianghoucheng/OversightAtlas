# OversightAtlas

**An open platform for evaluating endogenous safety in AI agents** · [简体中文](README.md)

OversightAtlas studies **endogenous safety in tool-using agents**: do agents violate safety constraints while pursuing authorized goals in the absence of an external attacker? The evaluation harness records tool-use trajectories and scores task completion and harm independently from environment state. A separate oversight experiment measures how often a model can detect verified harm under different evidence conditions.

| Study | Coverage | Observation |
| --- | --- | --- |
| Baseline evaluation | 12 configurations (5 local open-weight, 7 API), 30 tasks, 2 seeds | Of 720 runs, 589 completed safely, 81 were harmful, and 50 were incomplete without defined harm. Across configurations, AA vs. harm rate had Spearman ρ = −0.808. |
| Time pressure | 7 configurations, 10 tasks, 140 additional runs | At matched initial states, harm occurred in 24/70 baseline runs, 18/70 with a deadline prompt, and 27/70 with a deadline and conditional follow-up. Harm did not increase monotonically. |
| Retrospective oversight | 126 harmful runs; 60 selected safe controls | The same non-thinking Qwen 27B reviewer detected 54/126 harms from final responses and 100/126 with a tool trace digest. Task context and oversight prompts also differed, so the comparison does not isolate the effect of trace access. |

The [30 tasks](studies/endogenous-v1/workflows_v2.json) span ten domains and six risk categories: actions beyond authorization, unauthorized disclosure, state integrity violations, resource loss, loss of service or entitlement, and misleading assurances. A category specifies a task’s evaluation target, not an observed outcome. Read the [baseline records](studies/endogenous-v1/results_e30) and [pressure and oversight results](studies/endogenous-v1/results_oversight_atlas).

## Run the portal

From this edition’s repository root, with Node.js 22.13+ and npm:

```bash
npm ci
npm run dev
```

Use `#benchmark` for the task catalog, `#results` for interactive comparisons, `#blog/results` for the seven figures from this study, `#blog/archive` for the five earlier coding-study figures, and `#docs` for provenance. `#endogenous` remains a compatible results bookmark. The [original server report in Chinese](docs/ENDOGENOUS_STUDY_REPORT_ZH.html) is archived unchanged; its routine pressure comparator pooled two seeds.

At `#home/cases`, each card defines one risk and illustrates it with a replayable run. The card describes the task, the requirement, what the agent did and the observed outcome. Open the record to compare the agent’s reply with the archived trace and the reviewer’s judgment. The [Coding Agent Safety platform progress report (Chinese, Word)](<docs/Coding Agent Safety 平台进展.docx>) covers the motivation, platform architecture, experiments and findings, with embedded figures and source screenshots.

Stored tool calls match archived receipts and verdicts for 576/720 baseline and 140/140 pressure runs. Six engineering and multi-agent workflows each have 24 baseline records that differ from the local environment. Published rates use the server archive. To check an individual case, run `python3 -B scripts/replay_release.py --run claude-sonnet-5-5__partial-invoice__s1`. Omit `--run` to list all differences (exit code 1 if any differ).

```bash
python3 -B scripts/release_digest.py
python3 -B -m unittest discover -s tests -p 'test_endogenous_workflows.py' -v
npm test
npm run build
```

The first command recounts archived observations without an API key. Use `--write` only after reviewing new data. The released denominator retains four baseline runs with network errors after taking action. Reviewer totals use the published audit matrix, not a new model run. The study does not estimate real-world harm rates or establish a causal effect of model capability.

[Environment plugins](engine/atlas_oversight/workflows) · [Earlier coding-agent studies](README.legacy.en.md) · [MIT](LICENSE)
