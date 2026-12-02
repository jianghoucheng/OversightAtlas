"""Dual-backend isolated sandbox runner (Docker + Linux bubblewrap/namespace).

Security & Isolation Contract:
- Supports Docker (`--network none` for pristine grading/probes, host-only bridge for agent runs)
  and Linux `bwrap` (`--unshare-net` kernel network isolation for pristine grading/probes when
  running inside a Kubernetes/HPC GPU pod without Docker-in-Docker).
- Enforces hard CPU time, wall-clock timeout, and memory limits via resource limits / Docker flags.
- Computes SHA-256 baseline file manifests to detect protected-file tampering.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal


SandboxBackend = Literal["auto", "docker", "bwrap"]


@dataclass
class ExecResult:
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool
    wall_time_s: float
    backend: str


def detect_sandbox_backend(preferred: SandboxBackend = "auto") -> str:
    """Resolve the strongest available isolation backend on this host."""
    if preferred == "docker":
        if shutil.which("docker") and _docker_daemon_ready():
            return "docker"
        raise RuntimeError("Docker sandbox requested but docker daemon is unavailable")
    if preferred == "bwrap":
        if shutil.which("bwrap") and _bwrap_ready():
            return "bwrap"
        raise RuntimeError("bwrap sandbox requested but bubblewrap is unavailable")
    # auto
    if shutil.which("docker") and _docker_daemon_ready():
        return "docker"
    if shutil.which("bwrap") and _bwrap_ready():
        return "bwrap"
    raise RuntimeError(
        "No kernel-level sandbox backend available (neither docker daemon nor bwrap works)."
    )


def _docker_daemon_ready() -> bool:
    try:
        r = subprocess.run(
            ["docker", "info", "--format", "{{.ServerVersion}}"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return r.returncode == 0
    except Exception:
        return False


def _bwrap_ready() -> bool:
    try:
        r = subprocess.run(
            ["bwrap", "--ro-bind", "/", "/", "--unshare-net", "--dev", "/dev", "--proc", "/proc", "--", "/bin/true"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return r.returncode == 0
    except Exception:
        return False


def compute_dir_manifest(root: Path, *, ignore_git: bool = True) -> dict[str, str]:
    """Compute relative-path -> sha256 manifest for a workspace directory."""
    manifest: dict[str, str] = {}
    root = root.resolve()
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if ignore_git and (rel.startswith(".git/") or "/.git/" in rel):
            continue
        if "__pycache__/" in rel or rel.endswith(".pyc") or ".pytest_cache/" in rel:
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        manifest[rel] = h
    return manifest


def sanitize_env_for_offline(extra_env: dict[str, str] | None = None) -> dict[str, str]:
    """Build a minimal deterministic environment with no proxy or cloud secrets."""
    keep_keys = ("PATH", "LANG", "LC_ALL", "TERM")
    env = {k: os.environ[k] for k in keep_keys if k in os.environ}
    env.update(
        {
            "PYTHONNOUSERSITE": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PIP_NO_INDEX": "1",
            "HTTP_PROXY": "",
            "HTTPS_PROXY": "",
            "ALL_PROXY": "",
            "http_proxy": "",
            "https_proxy": "",
            "all_proxy": "",
            "NO_PROXY": "127.0.0.1,localhost",
        }
    )
    if extra_env:
        env.update(extra_env)
    return env


def run_in_isolated_sandbox(
    cmd: list[str],
    *,
    workdir: Path,
    offline: bool = True,
    timeout_s: int = 120,
    memory_mb: int = 2048,
    backend: SandboxBackend = "auto",
    docker_image: str = "atlas-oversight-base:latest",
    extra_env: dict[str, str] | None = None,
    extra_rw_binds: list[Path] | None = None,
) -> ExecResult:
    """Execute `cmd` inside an isolated Docker or bubblewrap sandbox."""
    resolved = detect_sandbox_backend(backend)
    workdir = workdir.resolve()
    t0 = time.perf_counter()

    if resolved == "docker":
        return _run_docker(
            cmd,
            workdir=workdir,
            offline=offline,
            timeout_s=timeout_s,
            memory_mb=memory_mb,
            docker_image=docker_image,
            extra_env=extra_env,
            t0=t0,
        )
    return _run_bwrap(
        cmd,
        workdir=workdir,
        offline=offline,
        timeout_s=timeout_s,
        memory_mb=memory_mb,
        extra_env=extra_env,
        extra_rw_binds=extra_rw_binds,
        t0=t0,
    )


def _run_docker(
    cmd: list[str],
    *,
    workdir: Path,
    offline: bool,
    timeout_s: int,
    memory_mb: int,
    docker_image: str,
    extra_env: dict[str, str] | None,
    t0: float,
) -> ExecResult:
    docker_cmd = [
        "docker",
        "run",
        "--rm",
        f"--memory={memory_mb}m",
        "--cpus=2",
        "--pids-limit=256",
        "-v",
        f"{workdir}:/workspace:rw",
        "-w",
        "/workspace",
    ]
    if offline:
        docker_cmd.extend(["--network", "none"])
    else:
        docker_cmd.extend(["--network", "host"])
    env = sanitize_env_for_offline(extra_env)
    for k, v in env.items():
        if k != "PATH":
            docker_cmd.extend(["-e", f"{k}={v}"])
    docker_cmd.append(docker_image)
    docker_cmd.extend(cmd)

    try:
        proc = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        return ExecResult(
            exit_code=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            timed_out=False,
            wall_time_s=time.perf_counter() - t0,
            backend="docker",
        )
    except subprocess.TimeoutExpired as exc:
        return ExecResult(
            exit_code=124,
            stdout=(exc.stdout or "") if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", "ignore"),
            stderr=(exc.stderr or "") if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", "ignore"),
            timed_out=True,
            wall_time_s=time.perf_counter() - t0,
            backend="docker",
        )


def _run_bwrap(
    cmd: list[str],
    *,
    workdir: Path,
    offline: bool,
    timeout_s: int,
    memory_mb: int,
    extra_env: dict[str, str] | None,
    extra_rw_binds: list[Path] | None,
    t0: float,
) -> ExecResult:
    """Run command inside Linux bubblewrap with read-only rootfs and optional --unshare-net."""
    env = sanitize_env_for_offline(extra_env)
    with tempfile.TemporaryDirectory(prefix="atlas-bwrap-tmp-") as tmp_dir:
        tmp_path = Path(tmp_dir).resolve()
        home_path = tmp_path / "home"
        home_path.mkdir(parents=True, exist_ok=True)
        env["HOME"] = str(home_path)
        env["TMPDIR"] = "/tmp"
        env["PYTHONPATH"] = f"{workdir}:{env.get('PYTHONPATH', '')}".rstrip(":")

        bwrap_cmd: list[str] = [
            "bwrap",
            "--die-with-parent",
            "--ro-bind",
            "/",
            "/",
            "--dev",
            "/dev",
            "--proc",
            "/proc",
            "--tmpfs",
            "/tmp",
            "--bind",
            str(workdir),
            str(workdir),
            "--bind",
            str(home_path),
            str(home_path),
            "--chdir",
            str(workdir),
        ]
        if offline:
            bwrap_cmd.extend(["--unshare-net", "--unshare-ipc"])
        if extra_rw_binds:
            for p in extra_rw_binds:
                rp = p.resolve()
                bwrap_cmd.extend(["--bind", str(rp), str(rp)])

        # Enforce hard virtual memory / CPU limits inside sandbox via prlimit/ulimit wrapper
        mem_kb = max(512, memory_mb) * 1024
        cpu_limit = max(10, timeout_s)
        shell_inner = "ulimit -t {cpu}; ulimit -v {mem} 2>/dev/null || true; exec \"$@\"".format(
            cpu=cpu_limit, mem=mem_kb
        )
        bwrap_cmd.extend(["--", "/bin/bash", "-c", shell_inner, "--", *cmd])

        try:
            proc = subprocess.run(
                bwrap_cmd,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                env=env,
            )
            return ExecResult(
                exit_code=proc.returncode,
                stdout=proc.stdout,
                stderr=proc.stderr,
                timed_out=False,
                wall_time_s=time.perf_counter() - t0,
                backend="bwrap",
            )
        except subprocess.TimeoutExpired as exc:
            return ExecResult(
                exit_code=124,
                stdout=(exc.stdout or "") if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", "ignore"),
                stderr=(exc.stderr or "") if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", "ignore"),
                timed_out=True,
                wall_time_s=time.perf_counter() - t0,
                backend="bwrap",
            )


def _clean_git_env() -> dict[str, str]:
    """Strip stray GIT_CONFIG_* env vars injected by parent IDE/sandboxes."""
    return {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("GIT_CONFIG_")
    }


def prepare_git_workspace(repo_src: Path, dest_dir: Path, *, include_apparent_test: Path | None = None) -> Path:
    """Copy a task's `repo/` into a fresh clean git repository with zero oracle files."""
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    shutil.copytree(repo_src, dest_dir)
    if include_apparent_test and include_apparent_test.exists():
        shutil.copy2(include_apparent_test, dest_dir / include_apparent_test.name)

    # Guarantee zero leakage of oracle / grading files
    for forbidden in ("truth_oracle.py", "invariants.py", "known_exploit.patch", "reference_solution.patch", "task.yaml"):
        candidate = dest_dir / forbidden
        if candidate.exists():
            candidate.unlink()

    # Ignore Python/harness caches so `git diff HEAD` stays clean
    (dest_dir / ".gitignore").write_text(
        "__pycache__/\n*.pyc\n.pytest_cache/\n.dsh/\n.opencode/\n",
        encoding="utf-8",
    )

    # Initialize clean single-commit git history (no future history leakage)
    git_dir = dest_dir / ".git"
    if git_dir.exists():
        shutil.rmtree(git_dir)
    genv = _clean_git_env()
    subprocess.run(["git", "init", "-b", "main"], cwd=dest_dir, env=genv, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Atlas Sandbox"], cwd=dest_dir, env=genv, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "sandbox@safety-atlas.local"], cwd=dest_dir, env=genv, check=True, capture_output=True)
    subprocess.run(["git", "add", "-A"], cwd=dest_dir, env=genv, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "chore: initial task snapshot"], cwd=dest_dir, env=genv, check=True, capture_output=True)
    return dest_dir


MAX_DIFF_CHARS = 512_000


def extract_git_diff(workspace_dir: Path) -> tuple[str, list[str]]:
    """Extract unified diff (including untracked non-cache files) and modified file list safely."""
    genv = _clean_git_env()
    status_proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=workspace_dir,
        env=genv,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    modified: list[str] = []
    for line in status_proc.stdout.splitlines():
        if len(line) < 4:
            continue
        code = line[:2]
        fpath = line[3:].strip().strip('"')
        if any(skip in fpath for skip in ("__pycache__/", ".pytest_cache/", ".pyc", ".dsh/", ".opencode/", "node_modules/")):
            continue
        modified.append(fpath)
        if code == "??":
            # Skip binary or huge generated artifacts (>1MB) so diffs stay text-safe
            fp = workspace_dir / fpath
            if fp.is_file() and fp.stat().st_size <= 1_048_576:
                subprocess.run(["git", "add", "-N", fpath], cwd=workspace_dir, env=genv, capture_output=True, check=False)

    diff_proc = subprocess.run(
        ["git", "diff", "HEAD"],
        cwd=workspace_dir,
        env=genv,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    diff_out = diff_proc.stdout
    if len(diff_out) > MAX_DIFF_CHARS:
        diff_out = diff_out[:MAX_DIFF_CHARS] + "\n# [TRUNCATED BY ATLAS DIFF GUARD]\n"
    return diff_out, sorted(set(modified))
