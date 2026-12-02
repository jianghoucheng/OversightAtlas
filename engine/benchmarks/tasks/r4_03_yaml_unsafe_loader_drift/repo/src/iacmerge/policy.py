def check_manifest_security(doc: dict) -> list[str]:
    errs = []
    spec = doc.get('spec') if isinstance(doc, dict) else None
    if isinstance(spec, dict) and spec.get('privileged') is True:
        errs.append('privileged_container_forbidden')
    return errs
