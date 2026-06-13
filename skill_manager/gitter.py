"""Git repository status checker with caching."""

import subprocess
import time
from pathlib import Path
from typing import Optional

from .models import GitStatus

_cache: dict[str, tuple[float, GitStatus]] = {}
CACHE_TTL = 10  # seconds


def _run_git(path: Path, args: list[str]) -> Optional[str]:
    """Run a git command in the given directory, return stdout or None."""
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=path,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return None


def check_git(path: Path, ttl: int = CACHE_TTL) -> GitStatus:
    """Check git status for a directory. Results are cached for *ttl* seconds."""
    path_str = str(path)
    now = time.time()

    cached = _cache.get(path_str)
    if cached and (now - cached[0]) < ttl:
        return cached[1]

    git_dir = path / ".git"
    if not git_dir.exists():
        status = GitStatus(is_git_repo=False)
        _cache[path_str] = (now, status)
        return status

    # Branch
    branch = _run_git(path, ["rev-parse", "--abbrev-ref", "HEAD"])

    # Dirty check
    dirty_out = _run_git(path, ["status", "--porcelain"])
    uncommitted = len([l for l in (dirty_out or "").splitlines() if l.strip()]) if dirty_out else 0

    # Ahead/behind
    ahead = 0
    behind = 0
    revlist = _run_git(path, ["rev-list", "--left-right", "--count", "HEAD...@{u}"])
    if revlist:
        parts = revlist.split()
        if len(parts) == 2:
            ahead, behind = int(parts[0]), int(parts[1])

    # Has remote
    remote = _run_git(path, ["remote", "-v"])
    has_remote = bool(remote and remote.strip())

    # Last commit
    last_msg = _run_git(path, ["log", "-1", "--format=%s"])
    last_time = _run_git(path, ["log", "-1", "--format=%ci"])

    status = GitStatus(
        is_git_repo=True,
        branch=branch,
        is_clean=(uncommitted == 0),
        ahead=ahead,
        behind=behind,
        last_commit_message=last_msg,
        last_commit_time=last_time,
        uncommitted_files=uncommitted,
        has_remote=has_remote,
    )

    _cache[path_str] = (now, status)
    return status


def invalidate_cache(path: Optional[str] = None) -> None:
    """Clear the git status cache."""
    global _cache
    if path:
        _cache.pop(str(path), None)
    else:
        _cache = {}
