# Skill Manager 🔧

Unified CLI + Web dashboard for managing Claude Code skills and local projects.

## Quick Start

```bash
# Enter project
cd ~/Documents/skill-manager

# Activate venv
source .venv/bin/activate

# CLI: list all assets
python -m skill_manager list

# CLI: full-text search
python -m skill_manager search "bottleneck"

# CLI: manage tags
python -m skill_manager tag serenity-skill --add 供应链投资

# CLI: git status
python -m skill_manager status

# Web dashboard
python -m skill_manager serve
# → http://127.0.0.1:8181
```

## What It Manages

| Type | Count | Examples |
|------|-------|---------|
| **Global Skills** | 4 | serenity-skill, serenity-reply, serenity-stock-choke, serenity-zh |
| **Projects** | 12 | FinSight, TradingAgents, daily_stock_analysis, ... |
| **Built-in Skills** | 16 | deep-research, code-review, verify, ... |

## CLI Commands

```
skill-manager list       List all assets (--type, --tag, --search filters)
skill-manager show       Show asset details with metadata, git status
skill-manager search     Full-text search across all skill files
skill-manager tag        Add/remove/list tags on assets
skill-manager status     Git status overview for all repos
skill-manager serve      Start the Web dashboard
```

## Web Dashboard

Start with `skill-manager serve`, then open http://127.0.0.1:8181

- **Dashboard** — Grid view of all projects and skills with Git status indicators
- **Sidebar** — Filter by type (project/skill/builtin) or by custom tags
- **Search** — Real-time full-text search across all asset files
- **Skill Detail** — Rendered SKILL.md, metadata, triggers, file tree, Git info
- **Project Detail** — README preview, associated skills, tech stack
- **Git Status Page** — All repos at a glance (clean/dirty/ahead/behind)
- **Tag Management** — Add/remove tags inline on any asset

## Architecture

```
skill-manager/
├── skill_manager/          Python CLI + FastAPI backend
│   ├── scanner.py          Discovers skills and projects
│   ├── parser.py           Parses SKILL.md frontmatter
│   ├── gitter.py           Git status checker (cached)
│   ├── searcher.py         Full-text search engine
│   ├── catalog.py          Tag storage (JSON)
│   ├── watcher.py          File system watcher (watchdog)
│   ├── cli.py              Typer CLI
│   └── server.py           FastAPI + WebSocket
├── frontend/               React + Vite + Tailwind dashboard
│   └── src/
│       ├── api/            API client
│       ├── store/          Zustand state
│       ├── components/     UI components
│       └── pages/          Dashboard, Detail, Status pages
└── data/                   Runtime data (catalog, settings)
```

## Tech Stack

- **Backend**: Python 3, FastAPI, Pydantic v2, watchdog
- **CLI**: Typer + Rich
- **Frontend**: React 19, Vite 7, Tailwind v4, Zustand, react-markdown
