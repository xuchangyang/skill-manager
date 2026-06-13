"""Project type detection and analysis."""

from pathlib import Path

from .models import ProjectType


def detect_project_type(path: Path) -> ProjectType:
    """Detect the tech stack of a project directory."""
    if (path / "pyproject.toml").exists() or (path / "setup.py").exists() or (path / "requirements.txt").exists():
        return ProjectType.PYTHON
    if (path / "package.json").exists():
        return ProjectType.NODE
    if (path / "Cargo.toml").exists():
        return ProjectType.RUST
    if (path / "go.mod").exists():
        return ProjectType.GO
    return ProjectType.UNKNOWN


def is_project_directory(path: Path) -> bool:
    """Check if a directory looks like a project (has typical project markers)."""
    if not path.is_dir():
        return False
    markers = ["pyproject.toml", "setup.py", "requirements.txt",
               "package.json", "Cargo.toml", "go.mod", "SKILL.md"]
    if (path / ".git").exists():
        return True
    for marker in markers:
        if (path / marker).exists():
            return True
    return False


def count_files(path: Path, max_count: int = 10000) -> int:
    """Count files in a directory (non-recursive for speed, or capped)."""
    # For speed, just count top-level + one level deep
    count = 0
    try:
        for entry in path.iterdir():
            count += 1
            if entry.is_dir():
                try:
                    count += sum(1 for _ in entry.iterdir())
                except (PermissionError, OSError):
                    pass
            if count > max_count:
                break
    except (PermissionError, OSError):
        pass
    return count


def get_directory_size(path: Path) -> int:
    """Get total size of a directory in bytes (without .git)."""
    total = 0
    try:
        for entry in path.rglob("*"):
            if ".git" in entry.parts:
                continue
            if entry.is_file():
                try:
                    total += entry.stat().st_size
                except (OSError, PermissionError):
                    pass
    except (PermissionError, OSError):
        pass
    return total
