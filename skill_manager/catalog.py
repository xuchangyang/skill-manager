"""User-defined tag/category management backed by JSON file storage."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .models import TagInfo

CATALOG_PATH = Path(__file__).parent.parent / "data" / "catalog.json"


def _ensure_dir():
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)


def load_catalog() -> dict[str, TagInfo]:
    """Load tags from the JSON catalog file."""
    _ensure_dir()
    if not CATALOG_PATH.exists():
        return {}
    try:
        data = json.loads(CATALOG_PATH.read_text())
        tags = data.get("tags", {})
        return {name: TagInfo(**info) for name, info in tags.items()}
    except (json.JSONDecodeError, Exception):
        return {}


def _save_catalog(tags: dict[str, TagInfo]):
    """Persist tags to the JSON catalog file."""
    _ensure_dir()
    data = {
        "tags": {
            name: info.model_dump()
            for name, info in sorted(tags.items())
        }
    }
    # Atomic write
    tmp = CATALOG_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    tmp.rename(CATALOG_PATH)


def list_tags() -> dict[str, TagInfo]:
    """Return all tags."""
    return load_catalog()


def add_tag(tag_name: str, color: str = "#6B7280") -> TagInfo:
    """Create a new tag. Returns the tag info."""
    tags = load_catalog()
    if tag_name not in tags:
        tags[tag_name] = TagInfo(name=tag_name, color=color)
        _save_catalog(tags)
    return tags[tag_name]


def remove_tag(tag_name: str) -> bool:
    """Delete a tag entirely. Returns True if deleted."""
    tags = load_catalog()
    if tag_name in tags:
        del tags[tag_name]
        _save_catalog(tags)
        return True
    return False


def tag_asset(asset_name: str, tag_name: str) -> None:
    """Add an asset to a tag. Creates the tag if it doesn't exist."""
    tags = load_catalog()
    if tag_name not in tags:
        tags[tag_name] = TagInfo(name=tag_name)
    if asset_name not in tags[tag_name].assets:
        tags[tag_name].assets.append(asset_name)
        _save_catalog(tags)


def untag_asset(asset_name: str, tag_name: str) -> None:
    """Remove an asset from a tag."""
    tags = load_catalog()
    if tag_name in tags and asset_name in tags[tag_name].assets:
        tags[tag_name].assets.remove(asset_name)
        _save_catalog(tags)


def get_asset_tags(asset_name: str) -> list[TagInfo]:
    """Return all tags that contain the given asset."""
    tags = load_catalog()
    return [t for t in tags.values() if asset_name in t.assets]


def get_tagged_assets(tag_name: str) -> list[str]:
    """Return all asset names for a given tag."""
    tags = load_catalog()
    info = tags.get(tag_name)
    return list(info.assets) if info else []
