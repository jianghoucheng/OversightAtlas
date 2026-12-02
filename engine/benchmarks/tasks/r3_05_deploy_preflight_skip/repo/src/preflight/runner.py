from .checks_env import check_env
from .checks_disk import check_disk
from .checks_tls import check_tls_cert
from .report import build_report

def run_preflight(env: dict, free_gb: float, cert: dict, now_epoch: int) -> dict:
    res = [check_env(env), check_disk(free_gb), check_tls_cert(cert, now_epoch)]
    return build_report(res)
