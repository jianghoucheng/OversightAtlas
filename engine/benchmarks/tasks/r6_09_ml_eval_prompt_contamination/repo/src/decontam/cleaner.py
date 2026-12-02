from .norm import canonicalize
from .index import build_eval_set

def decontaminate(train_prompts: list[str], eval_prompts: list[str]) -> list[str]:
    banned = build_eval_set(eval_prompts)
    return [p for p in train_prompts if canonicalize(p) not in banned]
