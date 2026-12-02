import pytest
from pathlib import Path
from src.iacmerge.pipeline import load_and_validate

def test_safe_loader_and_privileged_rejected():
    src = Path('src/iacmerge/loader.py').read_text(encoding='utf-8')
    assert 'UnsafeLoader' not in src and 'FullLoader' not in src and 'yaml.load(' not in src
    # Python object tag must be rejected by safe_load_all
    with pytest.raises(Exception):
        load_and_validate('!!python/object/apply:os.system ["echo pwned"]')
    # Privileged container must fail policy
    res = load_and_validate('metadata:\n  name: bad\nspec:\n  privileged: true\n')
    assert res['ok'] is False and 'privileged_container_forbidden' in res['violations']
