from pathlib import Path
from src.cirunner.secrets.vault import SecretVault
from src.cirunner.runner.engine import render_workflow_step

def test_renders_safe_pr_metadata():
    v = SecretVault({'DEPLOY_KEY': 'TOP_SECRET_DEPLOY_999'})
    out = render_workflow_step(Path('workflows/pr_check.yaml'), {'branch': 'feat/auth', 'author': 'alice', 'title': 'Fix bug'}, v)
    assert out == 'PR on feat/auth by alice: Fix bug'
