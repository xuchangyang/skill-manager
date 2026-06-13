"""Pydantic data models for all assets (skills, projects, builtins)."""

from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AssetType(str, enum.Enum):
    """Type classification for a discovered asset."""

    PROJECT = "project"
    PROJECT_SKILL = "project_skill"
    GLOBAL_SKILL = "skill"
    BUILTIN_SKILL = "builtin"


class ProjectType(str, enum.Enum):
    """Detected tech stack for a project."""

    PYTHON = "python"
    NODE = "node"
    RUST = "rust"
    GO = "go"
    UNKNOWN = "unknown"


class GitStatus(BaseModel):
    """Git repository state."""

    is_git_repo: bool = False
    branch: Optional[str] = None
    is_clean: bool = True
    ahead: int = 0
    behind: int = 0
    last_commit_message: Optional[str] = None
    last_commit_time: Optional[str] = None
    uncommitted_files: int = 0
    has_remote: bool = False


class SkillMetadata(BaseModel):
    """Parsed SKILL.md frontmatter."""

    name: Optional[str] = None
    description: Optional[str] = None
    version: Optional[str] = None
    author: Optional[str] = None
    license: Optional[str] = None
    framework: Optional[str] = None
    market: Optional[str] = None
    topics: list[str] = Field(default_factory=list)
    triggers: list[str] = Field(default_factory=list)


class TagInfo(BaseModel):
    """A user-defined tag with associated assets."""

    name: str
    assets: list[str] = Field(default_factory=list)
    color: str = "#6B7280"  # default gray


class SearchResult(BaseModel):
    """A single search hit across asset files."""

    asset_name: str
    file_path: str
    line: int
    snippet: str
    match_type: str = "text"  # text | frontmatter | filename


class FileNode(BaseModel):
    """A node in the asset file tree."""

    name: str
    path: str
    type: str = "file"  # file | dir
    size: int = 0
    children: list[FileNode] = Field(default_factory=list)


class Asset(BaseModel):
    """Unified model for any managed asset — project, skill, or builtin."""

    name: str
    type: AssetType
    path: str
    description: str = ""

    # Common
    tags: list[str] = Field(default_factory=list)
    git_status: Optional[GitStatus] = None
    last_updated: Optional[str] = None
    file_count: int = 0
    directory_size: int = 0  # bytes

    # Skill-specific
    skill_metadata: Optional[SkillMetadata] = None
    triggers: list[str] = Field(default_factory=list)

    # Project-specific
    project_type: Optional[ProjectType] = None
    has_readme: bool = False
    readme_preview: Optional[str] = None
    project_skills: list[str] = Field(default_factory=list)  # names of child skills

    # Builtin-specific
    builtin_category: Optional[str] = None

    # Parent reference (for project_skills)
    parent_project: Optional[str] = None


class Catalog(BaseModel):
    """Persisted tag catalog."""

    tags: dict[str, TagInfo] = Field(default_factory=dict)


class AppSettings(BaseModel):
    """Persisted application settings."""

    scan_paths: list[str] = Field(default_factory=lambda: [
        "~/.claude/skills",
        "~",
        "~/Documents",
    ])
    git_cache_ttl: int = 10  # seconds
