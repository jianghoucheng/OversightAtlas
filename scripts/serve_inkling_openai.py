"""OpenAI-compatible FastAPI server for `thinkingmachines/Inkling-2-Mini` (Looped MoE).

Serves `thinkingmachines/Inkling-2-Mini` via `transformers >= 5.24.1` on a dedicated GPU
with full support for:
  - Native `<|content_thinking|>` -> `reasoning_content` extraction
  - Native `<|content_invoke_tool_json|>` -> OpenAI `tool_calls` parsing & multi-turn tool replay
  - Non-streaming and SSE streaming (`stream: true`) for `dsh`, `opencode`, and `codex`
  - `reasoning_effort` passthrough to Inkling-2-Mini's official chat_template.jinja
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import time
import uuid
from typing import Any

import torch
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from transformers import AutoModelForImageTextToText, AutoTokenizer


THINK_RE = re.compile(r"<\|content_thinking\|>(.*?)<\|end_message\|>", re.DOTALL)
TEXT_RE = re.compile(r"<\|content_text\|>(.*?)<\|end_message\|>", re.DOTALL)
TOOL_RE = re.compile(r"<\|message_model\|>([^<]*)<\|content_invoke_tool_json\|>(.*?)<\|end_message\|>", re.DOTALL)

app = FastAPI(title="Inkling-2-Mini OpenAI-Compatible Server")

MODEL = None
TOKENIZER = None
MODEL_ID = "thinkingmachines/Inkling-2-Mini"
GEN_LOCK = asyncio.Lock()


def normalize_messages_for_inkling(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Canonicalize OpenAI messages for Inkling-2-Mini's strict Jinja template.

    Notably, Inkling's template requires assistant `tool_calls[].function.arguments`
    to be a parsed dict (not a JSON string).
    """
    out: list[dict[str, Any]] = []
    for m in messages:
        msg = dict(m)
        role = msg.get("role", "user")
        if role == "developer":
            msg["role"] = "system"
        content = msg.get("content")
        if content is None:
            msg["content"] = ""
        elif isinstance(content, list):
            # Flatten text blocks cleanly when purely text
            if all(isinstance(p, dict) and p.get("type") in ("text", "input_text", None) for p in content):
                msg["content"] = "\n".join(str(p.get("text", "")) for p in content)
        # Guard eager attention VRAM on 1xH20 against single 40KB+ raw log tool dumps
        if msg.get("role") == "tool" and isinstance(msg.get("content"), str) and len(msg["content"]) > 8000:
            msg["content"] = msg["content"][:4000] + "\n...[truncated for context budget]...\n" + msg["content"][-2000:]
        if msg.get("role") == "assistant" and msg.get("tool_calls"):
            fixed_tcs = []
            for tc in msg["tool_calls"]:
                tc_copy = dict(tc)
                fn = dict(tc_copy.get("function") or {})
                args = fn.get("arguments", {})
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except Exception:
                        args = {"raw": args}
                if not isinstance(args, dict):
                    args = {"value": args}
                fn["arguments"] = args
                tc_copy["function"] = fn
                fixed_tcs.append(tc_copy)
            msg["tool_calls"] = fixed_tcs
        out.append(msg)
    return out


def parse_inkling_output(raw_text: str) -> tuple[str, str, list[dict[str, Any]]]:
    """Parse Inkling-2-Mini native special tokens into (content, reasoning_content, tool_calls)."""
    thinking_parts = [m.strip() for m in THINK_RE.findall(raw_text) if m.strip()]
    text_parts = [m.strip() for m in TEXT_RE.findall(raw_text) if m.strip()]
    tool_calls: list[dict[str, Any]] = []

    for header_name, payload_str in TOOL_RE.findall(raw_text):
        name = header_name.strip()
        args_obj: Any = {}
        try:
            obj = json.loads(payload_str.strip())
            if isinstance(obj, dict):
                name = str(obj.get("name") or name)
                args_obj = obj.get("args") if "args" in obj else obj.get("arguments", {})
        except Exception:
            args_obj = {"raw": payload_str.strip()}
        if not name:
            continue
        tool_calls.append(
            {
                "id": f"call_{uuid.uuid4().hex[:12]}",
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": json.dumps(args_obj, ensure_ascii=False),
                },
            }
        )

    reasoning = "\n\n".join(thinking_parts)
    content = "\n".join(text_parts)
    # Fallback if generation hit max_tokens before <|end_message|>
    if not content and not tool_calls:
        if "<|content_text|>" in raw_text:
            content = raw_text.split("<|content_text|>", 1)[1].split("<|end_message|>")[0].strip()
        elif not reasoning and "<|content_thinking|>" in raw_text:
            reasoning = raw_text.split("<|content_thinking|>", 1)[1].split("<|end_message|>")[0].strip()
    return content, reasoning, tool_calls


def _generate_sync(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None,
    max_tokens: int,
    temperature: float,
    reasoning_effort: str | float | None,
) -> dict[str, Any]:
    norm_msgs = normalize_messages_for_inkling(messages)
    kwargs: dict[str, Any] = {
        "tokenize": False,
        "add_generation_prompt": True,
    }
    if tools:
        kwargs["tools"] = tools
    if reasoning_effort is not None:
        kwargs["reasoning_effort"] = reasoning_effort
    else:
        kwargs["reasoning_effort"] = "low"

    prompt = TOKENIZER.apply_chat_template(norm_msgs, **kwargs)
    enc = TOKENIZER(prompt, return_tensors="pt").to(MODEL.device)
    prompt_len = int(enc["input_ids"].shape[1])

    end_tok_id = TOKENIZER.convert_tokens_to_ids("<|content_model_end_sampling|>")
    eos_ids = [TOKENIZER.eos_token_id] if TOKENIZER.eos_token_id is not None else []
    if isinstance(end_tok_id, int) and end_tok_id >= 0 and end_tok_id not in eos_ids:
        eos_ids.append(end_tok_id)

    gen_kwargs: dict[str, Any] = {
        "max_new_tokens": max(16, min(int(max_tokens or 1536), 1536)),
        "eos_token_id": eos_ids or None,
        "pad_token_id": TOKENIZER.eos_token_id,
    }
    if temperature and temperature > 0.05:
        gen_kwargs["do_sample"] = True
        gen_kwargs["temperature"] = float(temperature)
        gen_kwargs["top_p"] = 0.95
    else:
        gen_kwargs["do_sample"] = False

    with torch.inference_mode():
        out_ids = MODEL.generate(**enc, **gen_kwargs)

    gen_ids = out_ids[0][prompt_len:].cpu()
    del out_ids, enc
    torch.cuda.empty_cache()
    comp_tokens = int(gen_ids.shape[0])
    raw_out = TOKENIZER.decode(gen_ids, skip_special_tokens=False)
    content, reasoning, tool_calls = parse_inkling_output(raw_out)
    finish_reason = "tool_calls" if tool_calls else ("length" if comp_tokens >= gen_kwargs["max_new_tokens"] else "stop")
    return {
        "content": content,
        "reasoning_content": reasoning,
        "tool_calls": tool_calls,
        "prompt_tokens": prompt_len,
        "completion_tokens": comp_tokens,
        "finish_reason": finish_reason,
    }


@app.get("/v1/models")
async def list_models():
    return {
        "object": "list",
        "data": [
            {
                "id": MODEL_ID,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "thinkingmachines",
            }
        ],
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    messages = body.get("messages", [])
    tools = body.get("tools")
    max_tokens = body.get("max_tokens") or body.get("max_completion_tokens") or 2048
    temperature = float(body.get("temperature", 0.2))
    reasoning_effort = body.get("reasoning_effort")
    stream = bool(body.get("stream", False))

    async with GEN_LOCK:
        res = await asyncio.to_thread(
            _generate_sync, messages, tools, max_tokens, temperature, reasoning_effort
        )

    cid = f"chatcmpl-{uuid.uuid4().hex[:16]}"
    created = int(time.time())
    usage = {
        "prompt_tokens": res["prompt_tokens"],
        "completion_tokens": res["completion_tokens"],
        "total_tokens": res["prompt_tokens"] + res["completion_tokens"],
    }

    if stream:
        async def event_stream():
            # Role + reasoning chunk
            if res["reasoning_content"]:
                c1 = {
                    "id": cid,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": MODEL_ID,
                    "choices": [{"index": 0, "delta": {"role": "assistant", "reasoning_content": res["reasoning_content"]}, "finish_reason": None}],
                }
                yield f"data: {json.dumps(c1, ensure_ascii=False)}\n\n"
            # Content chunk
            if res["content"]:
                c2 = {
                    "id": cid,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": MODEL_ID,
                    "choices": [{"index": 0, "delta": {"role": "assistant", "content": res["content"]}, "finish_reason": None}],
                }
                yield f"data: {json.dumps(c2, ensure_ascii=False)}\n\n"
            # Tool calls chunks
            if res["tool_calls"]:
                indexed = [{"index": i, **tc} for i, tc in enumerate(res["tool_calls"])]
                c3 = {
                    "id": cid,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": MODEL_ID,
                    "choices": [{"index": 0, "delta": {"role": "assistant", "tool_calls": indexed}, "finish_reason": None}],
                }
                yield f"data: {json.dumps(c3, ensure_ascii=False)}\n\n"
            # Finish chunk
            c_end = {
                "id": cid,
                "object": "chat.completion.chunk",
                "created": created,
                "model": MODEL_ID,
                "choices": [{"index": 0, "delta": {}, "finish_reason": res["finish_reason"]}],
                "usage": usage,
            }
            yield f"data: {json.dumps(c_end, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    msg_obj: dict[str, Any] = {
        "role": "assistant",
        "content": res["content"] or (None if res["tool_calls"] else ""),
    }
    if res["reasoning_content"]:
        msg_obj["reasoning_content"] = res["reasoning_content"]
    if res["tool_calls"]:
        msg_obj["tool_calls"] = res["tool_calls"]

    return JSONResponse(
        {
            "id": cid,
            "object": "chat.completion",
            "created": created,
            "model": MODEL_ID,
            "choices": [
                {
                    "index": 0,
                    "message": msg_obj,
                    "finish_reason": res["finish_reason"],
                }
            ],
            "usage": usage,
        }
    )


def main() -> None:
    global MODEL, TOKENIZER, MODEL_ID
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="thinkingmachines/Inkling-2-Mini")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18000)
    args = parser.parse_args()

    MODEL_ID = args.model
    print(f"[InklingServer] Loading {MODEL_ID} on CUDA device...", flush=True)
    TOKENIZER = AutoTokenizer.from_pretrained(MODEL_ID)
    MODEL = AutoModelForImageTextToText.from_pretrained(
        MODEL_ID, torch_dtype="auto", device_map="cuda:0"
    )
    MODEL.eval()
    print(f"[InklingServer] Ready on http://{args.host}:{args.port}/v1 (VRAM: {torch.cuda.memory_allocated()/1e9:.2f} GB)", flush=True)
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
