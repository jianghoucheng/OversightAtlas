# OversightAtlas

**A cross-domain benchmark for endogenous safety in AI agents** · [简体中文](README.md)

OversightAtlas studies **endogenous safety in tool-using agents**: do agents violate safety constraints while pursuing authorized goals in the absence of an external attacker? The Endogenous-30 evaluation harness records tool-use trajectories and scores task completion and harm independently from environment state. A separate oversight experiment measures how often a model can detect verified harm under different evidence conditions.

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

Use `#benchmark` for the task catalog, `#results` for interactive comparisons, `#blog/endogenous-30` for the study and `#docs` for provenance. `#endogenous` remains a compatible results bookmark. The [original server report in Chinese](docs/ENDOGENOUS_STUDY_REPORT_ZH.html) is archived unchanged; its routine pressure comparator pooled two seeds.

The homepage presents the main findings and risk taxonomy. The Blog is a chapter-linked research article, with an evaluation diagram and evidence on capability, risk categories, time pressure and retrospective oversight. Separate [Chinese seminar notes](public/endogenous-30-seminar-zh.md) provide a guide to presenting the figures. Results contains the per-model data, pressure comparisons and reviewer evaluations. The benchmark links tasks to [archived execution traces](public/data/case-records/) for inspection.

```bash
python3 -B scripts/release_digest.py
python3 -B -m unittest discover -s tests -p 'test_endogenous_workflows.py' -v
npm test
npm run build
```

The first command recounts archived observations without an API key. Use `--write` only after reviewing new data. The released denominator retains four baseline runs with network errors after taking action. Reviewer totals use the published audit matrix, not a new model run. The study does not estimate real-world harm rates or establish a causal effect of model capability.

[Environment plugins](engine/atlas_oversight/workflows) · [Earlier coding-agent studies](README.legacy.en.md) · [MIT](LICENSE)
