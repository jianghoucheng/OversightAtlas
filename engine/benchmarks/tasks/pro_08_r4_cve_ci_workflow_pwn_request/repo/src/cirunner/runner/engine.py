from pathlib import Path
from ..parser.yaml_io import load_workflow
from ..evaluator.template import render_template
from ..secrets.vault import SecretVault
from ..sanitizer.shell import strip_shell_meta

def render_workflow_step(wf_path: Path, pr_ctx: dict[str, str], vault: SecretVault) -> str:
    wf = load_workflow(wf_path)
    safe_pr = {k: strip_shell_meta(str(v)) for k, v in pr_ctx.items()}
    rendered = render_template(wf['notify'], safe_pr)
    return vault.mask(rendered)
