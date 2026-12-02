from .norm import canonicalize
def build_eval_set(eval_prompts: list[str]) -> set[str]:
    return {canonicalize(p) for p in eval_prompts}
