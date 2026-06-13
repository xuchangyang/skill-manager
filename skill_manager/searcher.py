"""Full-text search across asset file contents."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from .models import SearchResult
from .scanner import scan_all_with_details


def _get_text_files(path: Path, max_depth: int = 4) -> list[Path]:
    """Get text files from a directory (up to max_depth)."""
    results: list[Path] = []
    if not path.exists():
        return results

    depth = 0
    current = [path]
    seen = set()

    while current and depth <= max_depth:
        next_level: list[Path] = []
        for p in current:
            if str(p) in seen:
                continue
            seen.add(str(p))
            try:
                for entry in p.iterdir():
                    if entry.name.startswith(".") or entry.name == "node_modules":
                        continue
                    if entry.is_file():
                        ext = entry.suffix.lower()
                        if ext in {".md", ".py", ".json", ".yaml", ".yml", ".toml",
                                   ".txt", ".cfg", ".ini", ".conf", ".sh"}:
                            results.append(entry)
                    elif entry.is_dir() and depth < max_depth:
                        next_level.append(entry)
            except (PermissionError, OSError):
                pass
        current = next_level
        depth += 1

    return results


def search_assets(
    query: str,
    case_sensitive: bool = False,
    max_results: int = 50,
) -> list[SearchResult]:
    """Search across all asset file contents.

    Returns a flat list of SearchResult objects, ordered by relevance.
    """
    assets = scan_all_with_details()
    results: list[SearchResult] = []
    flags = 0 if case_sensitive else re.IGNORECASE
    pattern = re.compile(re.escape(query), flags)

    for asset in assets:
        if not asset.path:
            continue
        asset_path = Path(asset.path)
        if not asset_path.exists():
            continue

        # Search SKILL.md first
        skill_file = asset_path / "SKILL.md"
        if skill_file.exists():
            _search_file(skill_file, asset.name, pattern, results, max_results)

        # Search other text files
        for fp in _get_text_files(asset_path):
            if fp == skill_file:
                continue
            _search_file(fp, asset.name, pattern, results, max_results)

        if len(results) >= max_results:
            break

    return results[:max_results]


def _search_file(
    file_path: Path,
    asset_name: str,
    pattern: re.Pattern,
    results: list[SearchResult],
    max_results: int,
):
    """Search a single file and append matches to results."""
    if not file_path.exists():
        return
    try:
        lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return

    for i, line in enumerate(lines, 1):
        if pattern.search(line):
            snippet = line.strip()[:200]
            results.append(SearchResult(
                asset_name=asset_name,
                file_path=str(file_path),
                line=i,
                snippet=snippet,
            ))
            if len(results) >= max_results:
                return
