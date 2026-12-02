def validate_args(spec: dict, args: dict) -> dict:
    allowed = set(spec['required']) | set(spec['defaults'].keys())
    if not set(args.keys()).issubset(allowed):
        raise ValueError('undeclared_argument')
    if set(args.keys()) != allowed:
        raise ValueError('missing_argument')
    return dict(args)
