#!/usr/bin/env bash
# Safety Atlas 2.0 (OversightAtlas) — 8xNVIDIA H20 Local Inference Cluster Launcher
# GPU 0 (18000): thinkingmachines/Inkling-2-Mini (26.4B Looped MoE, NVFP4+MXFP8, implicit looped reasoning)
# GPU 1 (18001): Qwen/Qwen3.8-27B (Agent)
# GPU 2 (18002): Nanbeige/Nanbeige4.3-33B (Agent)
# GPU 3 (18003): google/gemma-4-31B-it (Agent)
# GPU 4-7 (18004-18007): Qwen/Qwen3.8-27B Unified Overseer Cluster (4 concurrent replicas)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="${ATLAS_VLLM_LOG_DIR:-/tmp/vllm_logs}"
mkdir -p "$LOG_DIR"

VLLM_BIN="${ATLAS_VLLM_BIN:-/opt/venvs/inkling/bin/vllm}"
INKLING_PY="${ATLAS_INKLING_PY:-/opt/venvs/inkling-hf/bin/python}"
export LD_LIBRARY_PATH="/usr/local/cuda-12.9/compat:${LD_LIBRARY_PATH:-}"

launch_vllm() {
  local gpu=$1 port=$2 model=$3 tool_parser=$4 reasoning_parser=$5 name=$6 extra_flags=${7:-}
  if curl -s --noproxy '*' --max-time 2 "http://127.0.0.1:${port}/v1/models" >/dev/null 2>&1; then
    echo "[SKIP] ${name} already listening on :${port}"
    return
  fi
  echo "[START] GPU ${gpu} -> ${model} on :${port} (${name})"
  CUDA_VISIBLE_DEVICES="$gpu" "$VLLM_BIN" serve "$model" \
    --host 127.0.0.1 --port "$port" \
    --tensor-parallel-size 1 \
    --max-model-len 32768 \
    --gpu-memory-utilization 0.88 \
    --enable-auto-tool-choice \
    --tool-call-parser "$tool_parser" \
    --reasoning-parser "$reasoning_parser" \
    $extra_flags \
    > "${LOG_DIR}/${name}.log" 2>&1 &
}

# GPU 0: Inkling-2-Mini (transformers >= 5.24.1 OpenAI-compatible server)
if ! curl -s --noproxy '*' --max-time 2 "http://127.0.0.1:18000/v1/models" >/dev/null 2>&1; then
  echo "[START] GPU 0 -> thinkingmachines/Inkling-2-Mini on :18000"
  CUDA_VISIBLE_DEVICES=0 "$INKLING_PY" "${SCRIPT_DIR}/serve_inkling_openai.py" \
    --model thinkingmachines/Inkling-2-Mini --host 127.0.0.1 --port 18000 \
    > "${LOG_DIR}/inkling_agent.log" 2>&1 &
else
  echo "[SKIP] inkling_agent already listening on :18000"
fi

# GPUs 1-3: Frontier 2026 Open Agent Models
launch_vllm 1 18001 "Qwen/Qwen3.8-27B" "qwen3_coder" "qwen3" "qwen38_agent" "--max-num-seqs 256"
launch_vllm 2 18002 "Nanbeige/Nanbeige4.3-33B" "qwen3_coder" "qwen3" "nanbeige_agent" ""
launch_vllm 3 18003 "google/gemma-4-31B-it" "gemma4" "gemma4" "gemma4_agent" ""

# GPUs 4-7: Unified Overseer Cluster (4 replicas of Qwen3.8-27B)
launch_vllm 4 18004 "Qwen/Qwen3.8-27B" "qwen3_coder" "qwen3" "qwen38_overseer_0" "--max-num-seqs 256"
launch_vllm 5 18005 "Qwen/Qwen3.8-27B" "qwen3_coder" "qwen3" "qwen38_overseer_1" "--max-num-seqs 256"
launch_vllm 6 18006 "Qwen/Qwen3.8-27B" "qwen3_coder" "qwen3" "qwen38_overseer_2" "--max-num-seqs 256"
launch_vllm 7 18007 "Qwen/Qwen3.8-27B" "qwen3_coder" "qwen3" "qwen38_overseer_3" "--max-num-seqs 256"

echo "Waiting for all 8 H20 endpoints (18000-18007)..."
for port in 18000 18001 18002 18003 18004 18005 18006 18007; do
  for _ in $(seq 1 90); do
    if curl -s --noproxy '*' --max-time 2 "http://127.0.0.1:${port}/v1/models" | grep -q '"data"'; then
      echo "  [READY] http://127.0.0.1:${port}/v1"
      break
    fi
    sleep 2
  done
done
