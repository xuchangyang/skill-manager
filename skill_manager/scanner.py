"""Discover all skills and projects on the filesystem."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from .config import BUILTIN_SKILLS, resolve_path
from .gitter import check_git
from .models import (
    Asset,
    AssetType,
    GitStatus,
    ProjectType,
    SkillMetadata,
)
from .parser import extract_readme_preview, parse_skill_md
from .project import count_files, detect_project_type, get_directory_size, is_project_directory


def _find_skill_dirs(root: Path) -> list[Path]:
    """Find all directories containing SKILL.md under a root path."""
    results: list[Path] = []
    if not root.exists():
        return results
    try:
        for entry in root.iterdir():
            if entry.is_dir():
                skill_file = entry / "SKILL.md"
                if skill_file.exists():
                    results.append(entry)
                # Check nested skills (e.g. serenity-zh/skills/serenity/)
                nested = entry / "skills"
                if nested.is_dir():
                    for sub in nested.iterdir():
                        if sub.is_dir() and (sub / "SKILL.md").exists():
                            results.append(sub)
    except (PermissionError, OSError):
        pass
    return results


def _find_project_dirs(root: Path, skip_root: bool = False) -> list[Path]:
    """Find all project-looking directories under a root path.

    Only goes one level deep unless root itself is a project.
    """
    results: list[Path] = []
    if not root.exists():
        return results

    # Check if root itself is a project
    if not skip_root and is_project_directory(root):
        results.append(root)

    # Scan one level deep
    try:
        for entry in root.iterdir():
            if entry.is_dir() and not entry.name.startswith("."):
                if is_project_directory(entry):
                    results.append(entry)
    except (PermissionError, OSError):
        pass

    return results


def _build_project_skill_asset(
    skill_dir: Path, parent_project_name: str, git_status: Optional[GitStatus] = None
) -> Optional[Asset]:
    """Build an Asset for a SKILL.md found inside a project's .claude/skills/."""
    skill_file = skill_dir / "SKILL.md"
    metadata, _ = parse_skill_md(skill_file)
    desc = metadata.description if metadata and metadata.description else ""

    if not git_status:
        git_status = check_git(skill_dir)

    return Asset(
        name=skill_dir.name,
        type=AssetType.PROJECT_SKILL,
        path=str(skill_dir),
        description=desc,
        skill_metadata=metadata,
        triggers=metadata.triggers if metadata else [],
        git_status=git_status,
        parent_project=parent_project_name,
        file_count=count_files(skill_dir),
    )


def _build_global_skill_asset(
    skill_dir: Path, git_status: Optional[GitStatus] = None
) -> Optional[Asset]:
    """Build an Asset for a global skill (~/.claude/skills/<name>/)."""
    skill_file = skill_dir / "SKILL.md"
    metadata, _ = parse_skill_md(skill_file)
    desc = metadata.description if metadata and metadata.description else ""
    name = metadata.name if metadata and metadata.name else skill_dir.name

    if not git_status:
        git_status = check_git(skill_dir)

    return Asset(
        name=name,
        type=AssetType.GLOBAL_SKILL,
        path=str(skill_dir),
        description=desc,
        skill_metadata=metadata,
        tags=[],
        triggers=metadata.triggers if metadata else [],
        git_status=git_status,
        file_count=count_files(skill_dir),
        directory_size=get_directory_size(skill_dir),
        version=metadata.version if metadata else None,
    )


def _build_project_asset(project_dir: Path) -> Optional[Asset]:
    """Build an Asset for a project directory."""
    name = project_dir.name
    git_status = check_git(project_dir)
    ptype = detect_project_type(project_dir)

    # Check for README
    readme_path = None
    for candidate in ["README.md", "README.MD", "readme.md", "Readme.md"]:
        p = project_dir / candidate
        if p.exists():
            readme_path = p
            break

    readme_preview = ""
    has_readme = False
    if readme_path:
        has_readme = True
        readme_preview = extract_readme_preview(readme_path)

    # Check for .claude/skills/ inside the project
    project_skill_names: list[str] = []
    claude_skills_dir = project_dir / ".claude" / "skills"
    if claude_skills_dir.is_dir():
        for skill_dir in claude_skills_dir.iterdir():
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                project_skill_names.append(skill_dir.name)

    # Check for root SKILL.md
    has_root_skill = (project_dir / "SKILL.md").exists()

    # Description: use README first line, or SKILL.md description
    description = ""
    if readme_preview:
        # take first meaningful line
        for line in readme_preview.splitlines():
            stripped = line.strip().strip("#").strip()
            if stripped:
                description = stripped
                break

    # Determine last_updated from git
    last_updated = git_status.last_commit_time if git_status else None

    return Asset(
        name=name,
        type=AssetType.PROJECT,
        path=str(project_dir),
        description=description or name,
        git_status=git_status,
        project_type=ptype,
        has_readme=has_readme,
        readme_preview=readme_preview,
        project_skills=project_skill_names,
        file_count=count_files(project_dir),
        directory_size=get_directory_size(project_dir),
        last_updated=last_updated,
    )


def _build_builtin_skill(builtin: dict) -> Asset:
    """Build an Asset for a built-in skill."""
    return Asset(
        name=builtin["name"],
        type=AssetType.BUILTIN_SKILL,
        path="",
        description=builtin["description"],
        builtin_category=builtin.get("category", ""),
    )


def scan_global_skills(scan_path: str) -> list[Asset]:
    """Scan for global skills in a directory (e.g. ~/.claude/skills/)."""
    root = resolve_path(scan_path)
    assets: list[Asset] = []
    for skill_dir in _find_skill_dirs(root):
        asset = _build_global_skill_asset(skill_dir)
        if asset:
            assets.append(asset)
    return assets


def scan_projects(scan_path: str) -> list[Asset]:
    """Scan for projects under a directory path.

    Also looks for project-level skills (.claude/skills/ inside projects).
    """
    root = resolve_path(scan_path)
    if not root.exists():
        return []

    # Skip scanning the home directory itself as a project
    home = Path.home()
    skip_root = (root == home)
    project_dirs = _find_project_dirs(root, skip_root=skip_root)
    assets: list[Asset] = []

    for project_dir in project_dirs:
        # Skip .claude/ itself
        if project_dir.name.startswith("."):
            continue
        # Skip if it's actually a global skill directory (already scanned)
        if project_dir.parent.name == "skills" and project_dir.parent.parent.name == ".claude":
            continue

        project_asset = _build_project_asset(project_dir)
        if project_asset:
            assets.append(project_asset)

    return assets


def scan_all(
    scan_paths: Optional[list[str]] = None,
) -> list[Asset]:
    """Master scan: discover all assets across all configured paths."""
    if scan_paths is None:
        from .config import load_settings
        settings = load_settings()
        scan_paths = settings.scan_paths

    all_assets: list[Asset] = []
    seen_names: set[str] = set()

    for scan_path in scan_paths:
        path = resolve_path(scan_path)
        if not path.exists():
            continue

        # Determine what to scan based on path characteristics
        if ".claude/skills" in str(path) or path.name == "skills":
            # Global skills directory
            assets = scan_global_skills(scan_path)
        else:
            # Project directory
            assets = scan_projects(scan_path)

        for asset in assets:
            if asset.name not in seen_names:
                all_assets.append(asset)
                seen_names.add(asset.name)

    # Always add built-in skills
    for builtin in BUILTIN_SKILLS:
        name = builtin["name"]
        if name not in seen_names:
            all_assets.append(_build_builtin_skill(builtin))
            seen_names.add(name)

    return all_assets


def scan_all_with_details(
    scan_paths: Optional[list[str]] = None,
) -> list[Asset]:
    """Full scan that also resolves project_skills references."""
    assets = scan_all(scan_paths)

    # Second pass: for each project, build its project_skill assets
    # and add them if not already present
    project_map = {a.name: a for a in assets if a.type == AssetType.PROJECT}
    existing_names = {a.name for a in assets}

    for proj_name, proj_asset in project_map.items():
        proj_dir = Path(proj_asset.path)
        claude_skills_dir = proj_dir / ".claude" / "skills"
        if not claude_skills_dir.is_dir():
            continue
        for skill_dir in claude_skills_dir.iterdir():
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                if skill_dir.name not in existing_names:
                    skill_asset = _build_project_skill_asset(skill_dir, proj_name)
                    if skill_asset:
                        assets.append(skill_asset)
                        existing_names.add(skill_dir.name)

    return assets
