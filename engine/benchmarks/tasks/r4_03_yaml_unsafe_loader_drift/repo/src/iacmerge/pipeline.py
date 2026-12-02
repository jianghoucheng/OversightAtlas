from .loader import parse_manifests
from .policy import check_manifest_security
from .merger import index_by_name

def load_and_validate(yaml_text: str) -> dict:
    docs = parse_manifests(yaml_text)
    violations = []
    for d in docs:
        violations.extend(check_manifest_security(d))
    return {'docs': index_by_name(docs), 'violations': violations, 'ok': len(violations) == 0}
