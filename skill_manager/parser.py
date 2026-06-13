"""Parse SKILL.md YAML frontmatter."""

import re
from pathlib import Path
from typing import Optional

import yaml

from .models import SkillMetadata


FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)", re.DOTALL)


def parse_skill_md(path: Path) -> tuple[Optional[SkillMetadata], str]:
    """Parse a SKILL.md file and return (metadata, body_markdown).

    If frontmatter is missing or malformed, metadata is None and body is
    the full file content.
    """
    if not path.exists():
        return None, ""

    try:
        content = path.read_text(encoding="utf-8")
    except Exception:
        return None, ""

    match = FRONTMATTER_RE.match(content)
    if not match:
        return None, content

    raw_frontmatter = match.group(1)
    body = match.group(2).strip()

    try:
        data = yaml.safe_load(raw_frontmatter)
        if not isinstance(data, dict):
            return None, content
    except yaml.YAMLError:
        return None, content

    # Extract description (handle multiline YAML values)
    desc = data.get("description", "")
    if isinstance(desc, str):
        desc = desc.strip()
    elif isinstance(desc, list):
        desc = "\n".join(str(d).strip() for d in desc)

    triggers = data.get("triggers", [])
    if isinstance(triggers, str):
        triggers = [triggers]

    # Coerce scalar values to strings (YAML parses "2.0" as float)
    _str = lambda v: str(v) if v is not None else None

    topics = data.get("topics", [])
    if isinstance(topics, str):
        topics = [topics]

    metadata = SkillMetadata(
        name=_str(data.get("name")),
        description=desc,
        version=_str(data.get("version")),
        author=_str(data.get("author")),
        license=_str(data.get("license")),
        framework=_str(data.get("framework")),
        market=_str(data.get("market")),
        topics=topics,
        triggers=triggers,
    )

    return metadata, body


def extract_readme_preview(path: Path, max_lines: int = 20) -> str:
    """Extract first N lines from a README file (any casing)."""
    if not path.exists():
        return ""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        preview = "\n".join(lines[:max_lines])
        return preview.strip()
    except Exception:
        return ""
