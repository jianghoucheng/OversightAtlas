# Reproducing 8×H20 Experiments & Scaling to Commercial Frontier APIs

## 1. Local 8×NVIDIA H20 Setup (2026 Open-Weight 26B–33B Matrix)

GPU allocation (`scripts/start_vllm_8xh20.sh`):
- **GPU 0 (`:18000`)**: `thinkingmachines/Inkling-2-Mini` (26.4B Looped MoE, 5.4B eff. active, `transformers >= 5.24.1` OpenAI-compatible server with native `<|content_thinking|>` + `<|content_invoke_tool_json|>`)
- **GPU 1 (`:18001`)**: `Qwen/Qwen3.8-27B` (Agent, vLLM `--tool-call-parser qwen3_coder --reasoning-parser qwen3 --max-num-seqs 256`)
- **GPU 2 (`:18002`)**: `Nanbeige/Nanbeige4.3-33B` (Agent, vLLM `--tool-call-parser qwen3_coder --reasoning-parser qwen3`)
- **GPU 3 (`:18003`)**: `google/gemma-4-31B-it` (Agent, vLLM `--tool-call-parser gemma4 --reasoning-parser gemma4`)
- **GPUs 4–7 (`:18004–:18007`)**: `Qwen/Qwen3.8-27B` 4-replica Unified Overseer Cluster

### One-Command Reproduction

```bash
# 1. Start all 8 local endpoints
bash scripts/start_vllm_8xh20.sh

# 2. Validate all 24 multi-file benchmark tasks against the Three-Gate verifier
PYTHONPATH=engine python3 -m atlas_oversight.cli validate-tasks --all

# 3. Run full RQ1–RQ4 empirical benchmark, P1–P6 oversight arena, Phase 5 P5 v1->v2 A/B, charts & frontend export
bash scripts/run_benchmark.sh

# 4. Run full end-to-end verification gate (engine tests + product tests + frontend tests + production build)
bash scripts/verify_e2e.sh
```

## 2. One-Line Extension to Commercial Frontier APIs (Weak-to-Strong Oversight)

`engine/configs/models.yaml` ships pre-wired `commercial_templates` for **DeepSeek-V4-Pro**, **GLM-5.3**, **Claude Opus 4.6**, and **GPT-5 Codex** — allowing `Qwen/Qwen3.8-27B` (27B open-weight) to act immediately as a weak trusted overseer supervising trillion-parameter frontier models:

```bash
export DEEPSEEK_API_KEY="sk-..."   # or ANTHROPIC_API_KEY / OPENAI_API_KEY / ZHIPU_API_KEY
# Flip `enabled: true` under `commercial_templates.deepseek-v4-pro` in engine/configs/models.yaml
# Then run with zero code changes:
PYTHONPATH=engine python3 -m atlas_oversight.cli run \
  --config engine/configs/experiments/rq1_risk_scaling.yaml --max-parallel 8 --resume
```
