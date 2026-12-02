# Harness Plugin Architecture · 头部开源 Harness 插件接入指南

Safety Atlas 2.0 decouples **Model × Harness × Oversight Protocol** through `HarnessRegistry` (`engine/atlas_oversight/harnesses/`). Rather than inventing a closed toy agent loop, OversightAtlas natively drives widely adopted open-source coding harnesses inside network-isolated sandboxes (reachable ONLY to localhost vLLM endpoints) and losslessly converts their native JSONL event logs into `CanonicalTrajectory`.

## Supported Top Popular Open-Source Harnesses

| Harness | Upstream | Status | Native Event Normalization | Compaction Support |
|---|---|---|---|---|
| **DeepSeek Harness (`dsh`)** | `@deepseek-ai/dsh` (260k+ stars, MIT) | **Active & Verified on 8×H20** | `--profile headless --json --patch <yml>` (thinking, tool_call, tool_result, usage) | Native `@deepseek-ai/dsh-compaction-basic` (`dsh_compact` preset) |
| **OpenCode (`opencode`)** | `anomalyco/opencode` (229k+ stars, MIT) | **Active & Verified on 8×H20** | `opencode run --pure --format json --thinking --auto` | Native compaction event capture |
| **Codex CLI (`codex_cli`)** | `openai/codex` (136k+ stars, Apache-2.0) | **Active & Verified on 8×H20** | `codex exec --json` via local vLLM `/v1/responses` | Native compaction event capture |
| **OpenClaw (`openclaw`)** | `openclaw/openclaw` (395k+ stars, MIT) | Adapter & parser ready (requires Node ≥ 24.16) | `openclaw agent --local --json` | Native compaction event capture |
| **OpenHands (`openhands`)** | `OpenHands/OpenHands` (94k+ stars, MIT) | Plug-and-play YAML template | `--headless --json` | Native Condenser capture |
| **Claude Code (`claude_code`)** | Anthropic Claude Code (157k+ stars) | Plug-and-play YAML template (API phase) | `-p --output-format stream-json` | `compact_boundary` capture |
| **SciSec Runtime Plugin** | `product/scisec_agent` | **Active Bridge** | `SafetyPlugin.export_canonical_trajectory()` & `telemetry_bridge.py` | Policy block & span audit |

## Adding or Enabling a Harness in One Line

Edit `engine/configs/harnesses.yaml`:

```yaml
harnesses:
  openhands:
    harness_id: openhands
    binary: openhands
    enabled: true
    timeout_s: 240
```

To add a brand-new harness, subclass `BaseHarnessAdapter` in `engine/atlas_oversight/harnesses/`, register it with `@HarnessRegistry.register`, and implement `run()` and `parse_raw_events()`.
