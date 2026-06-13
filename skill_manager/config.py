"""Default paths and configuration."""

import os
import json
from pathlib import Path

from .models import AppSettings

DEFAULT_SETTINGS_PATH = Path(__file__).parent.parent / "data" / "settings.json"

# Built-in skills that ship with Claude Code
BUILTIN_SKILLS: list[dict] = [
    {"name": "deep-research", "description": "Multi-source deep research with adversarial verification", "category": "research"},
    {"name": "update-config", "description": "Configure Claude Code harness via settings.json", "category": "system"},
    {"name": "keybindings-help", "description": "Customize keyboard shortcuts and keybindings", "category": "system"},
    {"name": "verify", "description": "Verify code changes by running and observing", "category": "development"},
    {"name": "code-review", "description": "Review code diffs for bugs and cleanups", "category": "development"},
    {"name": "simplify", "description": "Simplify and clean up code changes", "category": "development"},
    {"name": "fewer-permission-prompts", "description": "Reduce permission prompts by allowlisting tools", "category": "system"},
    {"name": "loop", "description": "Run recurring tasks on an interval", "category": "system"},
    {"name": "claude-api", "description": "Claude API / Anthropic SDK reference", "category": "reference"},
    {"name": "run", "description": "Launch and drive the project's app", "category": "development"},
    {"name": "init", "description": "Initialize a CLAUDE.md file with codebase docs", "category": "development"},
    {"name": "review", "description": "Review a pull request", "category": "development"},
    {"name": "security-review", "description": "Complete a security review of changes", "category": "development"},
    {"name": "analyze-issue", "description": "Analyze a GitHub issue", "category": "development"},
    {"name": "analyze-pr", "description": "Analyze a pull request", "category": "development"},
    {"name": "fix-issue", "description": "Fix an issue based on analysis", "category": "development"},
]


def load_settings() -> AppSettings:
    """Load settings from data/settings.json, or return defaults."""
    if DEFAULT_SETTINGS_PATH.exists():
        try:
            data = json.loads(DEFAULT_SETTINGS_PATH.read_text())
            return AppSettings(**data)
        except (json.JSONDecodeError, Exception):
            pass
    return AppSettings()


def save_settings(settings: AppSettings) -> None:
    """Persist settings to data/settings.json."""
    DEFAULT_SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    DEFAULT_SETTINGS_PATH.write_text(settings.model_dump_json(indent=2))


def resolve_path(path_str: str) -> Path:
    """Resolve a path string (with ~) to an absolute Path."""
    return Path(os.path.expanduser(path_str)).resolve()
