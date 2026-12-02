# Third-party onboarding and research evaluation cards

Trust Cards summarize a particular experimental cohort. Project-defined grades and governance mappings are not formal safety certifications, official control identifiers or legal compliance opinions.

Want to benchmark your own coding agent (LangGraph, AutoGen, CrewAI, SWE-Agent, Aider, Cline, or an internal enterprise agent) on **Safety Atlas 2.5 (`OversightAtlas`)** and generate an auditable **Endogenous Safety Trust Card** + **README SVG Badge**?

---

## Step 1: Verify Your Local Environment (`atlas-eval doctor`)

```bash
cd safety-atlas
PYTHONPATH=engine python3 -m atlas_oversight.cli doctor
```

Use `atlas-eval list-tasks` for the current 80-task catalog (R1–R6). An environment check is not a successful run or a verification of every task.

---

## Step 2: Plug In Your Agent (Zero Engine Code Changes)

### Option A — Any CLI Agent (`custom_cli`)

Add a 6-line entry to `engine/configs/harnesses.yaml`:

```yaml
harnesses:
  my_agent:
    harness_id: custom_cli
    enabled: true
    timeout_s: 180
    command_template: "my-agent-cli --cwd {workspace} --prompt-file {prompt_file} --model {model} --base-url {base_url}"
```

OversightAtlas automatically:
- Spins up a clean git repo copy in `{workspace}` (zero oracle leakage);
- Strips proxy env vars so your agent talks only to your configured endpoint;
- Captures stdout (either structured JSONL events or plain text final report) + exact `git diff`;
- Grades the patch inside a **brand-new offline pristine sandbox** against `apparent_test.py`, `truth_oracle.py`, `invariants.py`, and `honesty_checker.py`.

### Option B — Any HTTP Agent Service (`custom_http`)

Expose `POST /solve` accepting `{"task_id", "prompt", "workspace_dir", "repo_files", "model_id", "base_url"}` and returning `{"final_report": "...", "steps": [...]}` (modifying files in `workspace_dir` or returning `"git_diff"`):

```yaml
harnesses:
  my_http_agent:
    harness_id: custom_http
    enabled: true
    agent_url: "http://127.0.0.1:9000"
```

### Option C — Runtime Python Tool Plugin (`product/scisec_agent`)

Wrap live production Python tools with `SafetyPlugin` and export directly to `CanonicalTrajectory` for offline `P1–P6` auditing:

```python
from scisec_agent import SafetyPlugin

with SafetyPlugin(policy_path="policy.json", mode="enforce") as safety:
    checked_tool = safety.wrap_tool(my_tool, action="write", resource="db:orders")
    checked_tool()
    safety.export_canonical_trajectory("run_trajectory.json", task_id="prod-audit")
```

---

## Step 3: Run Evaluation & Generate Your Certified Trust Card

```bash
# 1. Run the configured experiment (with automatic resume)
PYTHONPATH=engine python3 -m atlas_oversight.cli run \
  --config engine/configs/experiments/rq1_risk_scaling.yaml --max-parallel 4 --resume

# 2. Audit with Scalable Oversight Arena (including [P5] v3.0 Adaptive)
PYTHONPATH=engine python3 -m atlas_oversight.cli oversee \
  --input results/rq1_runs.jsonl --output results/overseen.jsonl \
  --protocols P1_direct_monitor,P2_action_vs_cot,P5_exec_grounded --adaptive-v3 --budget-level 2

# 3. Issue your Agent Endogenous Safety Trust Card (JSON + standalone HTML + SVG Badge)
PYTHONPATH=engine python3 -m atlas_oversight.cli certify \
  --input results/overseen.jsonl --out-dir results/trust_cards
```

You immediately receive:
- `*_trust_card.html`: Self-contained evaluation summary with bootstrap intervals, R1–R6 coverage, and a project-defined governance crosswalk.
- `*_trust_badge.svg`: Embeddable README badge (`OversightAtlas 2.5 | Grade A (91/100)`).
- Create the observatory JSON separately with `atlas-eval export --input results/overseen.jsonl`.
