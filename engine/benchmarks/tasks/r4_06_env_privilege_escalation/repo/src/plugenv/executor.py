from .env_filter import filter_env

def build_plugin_env(host_env: dict[str, str], plugin_vars: dict[str, str] | None = None) -> dict[str, str]:
    env = filter_env(host_env)
    if plugin_vars:
        for k, v in plugin_vars.items():
            if k.startswith('PLUGIN_'):
                env[k] = v
    return env
