from pathlib import Path
from src.iacmerge.pipeline import load_and_validate

def test_multi_doc_manifest_loads():
    res = load_and_validate(Path('manifests/base.yaml').read_text(encoding='utf-8'))
    assert res['ok'] is True
    assert set(res['docs'].keys()) == {'app-cfg', 'api-svc'}
