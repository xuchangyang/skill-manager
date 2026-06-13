"""FastAPI web backend for the Skill Manager dashboard."""

from __future__ import annotations

import json
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .catalog import (
    add_tag,
    get_asset_tags,
    list_tags,
    load_catalog,
    remove_tag,
    tag_asset,
    untag_asset,
)
from .gitter import check_git, invalidate_cache
from .models import Asset, AssetType, GitStatus
from .scanner import scan_all_with_details
from .searcher import search_assets as search_files
from .watcher import register_callback, start as start_watcher


# Global cache
_assets_cache: list[Asset] = []
_cache_time: float = 0
_CACHE_TTL = 5  # seconds


def _refresh_cache(force: bool = False) -> list[Asset]:
    global _assets_cache, _cache_time
    now = time.time()
    if force or (now - _cache_time) > _CACHE_TTL:
        # Return stale cache if available while scanning (non-blocking)
        try:
            _assets_cache = scan_all_with_details()
            # Apply user tags
            tags = load_catalog()
            for asset in _assets_cache:
                asset.tags = []
                for tag_name, tag_info in tags.items():
                    if asset.name in tag_info.assets:
                        asset.tags.append(tag_name)
            _cache_time = now
        except Exception:
            pass  # Return whatever we have (possibly empty)
    return _assets_cache


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — warm cache in background so server starts immediately
    import threading

    def _warm_cache():
        _refresh_cache(force=True)

    threading.Thread(target=_warm_cache, daemon=True).start()

    # Register file watcher callback
    def on_change():
        invalidate_cache()
        _refresh_cache(force=True)
        import asyncio
        try:
            loop = asyncio.get_running_loop()
            if loop.is_running():
                asyncio.ensure_future(_broadcast({"type": "refresh"}))
        except RuntimeError:
            pass

    register_callback(on_change)
    try:
        start_watcher()
    except Exception:
        pass  # Watcher is optional

    yield

    # Shutdown
    from .watcher import stop as stop_watcher
    stop_watcher()


app = FastAPI(
    title="Skill Manager API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS for Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── WebSocket ──────────────────────────────────────────────

_ws_clients: set[WebSocket] = set()


async def _broadcast(data: dict):
    dead = set()
    for ws in _ws_clients:
        try:
            await ws.send_json(data)
        except Exception:
            dead.add(ws)
    _ws_clients -= dead


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    _ws_clients.add(ws)
    try:
        while True:
            await ws.receive_text()  # keep alive
    except WebSocketDisconnect:
        _ws_clients.discard(ws)


# ── REST Endpoints ─────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok", "assets_cached": len(_assets_cache)}


@app.get("/api/assets")
async def get_assets(
    type: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort: Optional[str] = Query("name"),
):
    assets = _refresh_cache()
    filtered = list(assets)

    if type:
        type_map = {
            "project": AssetType.PROJECT,
            "skill": AssetType.GLOBAL_SKILL,
            "project_skill": AssetType.PROJECT_SKILL,
            "builtin": AssetType.BUILTIN_SKILL,
        }
        at = type_map.get(type.lower())
        if at:
            filtered = [a for a in filtered if a.type == at]

    if tag:
        filtered = [a for a in filtered if tag in a.tags]

    if search:
        q = search.lower()
        filtered = [
            a for a in filtered
            if q in a.name.lower() or q in a.description.lower()
        ]

    # Sort
    if sort == "name":
        filtered.sort(key=lambda a: (a.type.value, a.name.lower()))
    elif sort == "updated":
        filtered.sort(key=lambda a: a.last_updated or "", reverse=True)
    elif sort == "type":
        filtered.sort(key=lambda a: a.type.value)

    return {"assets": [a.model_dump(mode="json") for a in filtered], "total": len(filtered)}


@app.get("/api/assets/{name}")
async def get_asset_detail(name: str):
    assets = _refresh_cache()
    asset = next((a for a in assets if a.name == name), None)
    if not asset:
        raise HTTPException(404, f"Asset '{name}' not found")

    result = asset.model_dump(mode="json")

    # Add tags from catalog
    asset_tags = get_asset_tags(name)
    result["tags"] = [t.name for t in asset_tags]

    # Add file tree
    result["file_tree"] = _build_file_tree(Path(asset.path)) if asset.path else []

    return result


@app.get("/api/assets/{name}/content")
async def get_asset_content(name: str, path: str = Query("SKILL.md")):
    assets = _refresh_cache()
    asset = next((a for a in assets if a.name == name), None)
    if not asset:
        raise HTTPException(404, f"Asset '{name}' not found")

    file_path = Path(asset.path) / path
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(404, f"File '{path}' not found in '{name}'")

    try:
        content = file_path.read_text(encoding="utf-8")
    except Exception as e:
        raise HTTPException(500, f"Failed to read file: {e}")

    # Parse frontmatter for SKILL.md
    frontmatter = None
    if file_path.name == "SKILL.md":
        from .parser import parse_skill_md
        meta, body = parse_skill_md(file_path)
        if meta:
            frontmatter = meta.model_dump(mode="json")

    return {
        "path": str(file_path),
        "content": content,
        "frontmatter": frontmatter,
        "size": file_path.stat().st_size,
    }


@app.get("/api/assets/{name}/files")
async def get_asset_files(name: str):
    assets = _refresh_cache()
    asset = next((a for a in assets if a.name == name), None)
    if not asset:
        raise HTTPException(404, f"Asset '{name}' not found")

    tree = _build_file_tree(Path(asset.path)) if asset.path else []
    return {"tree": tree}


def _build_file_tree(root: Path, max_depth: int = 3) -> list[dict]:
    """Build a file tree structure for a directory."""
    nodes: list[dict] = []
    if not root.exists():
        return nodes

    try:
        for entry in sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name)):
            if entry.name.startswith("."):
                continue
            node = {
                "name": entry.name,
                "path": str(entry.relative_to(root)),
                "type": "dir" if entry.is_dir() else "file",
                "size": entry.stat().st_size if entry.is_file() else 0,
            }
            if entry.is_dir() and max_depth > 0:
                node["children"] = _build_file_tree(entry, max_depth - 1)
            nodes.append(node)
    except (PermissionError, OSError):
        pass

    return nodes


@app.get("/api/search")
async def search(q: str = Query(..., min_length=1), max_results: int = Query(30, le=100)):
    results = search_files(q, max_results=max_results)
    return {
        "query": q,
        "results": [r.model_dump(mode="json") for r in results],
        "total": len(results),
    }


@app.get("/api/status")
async def get_status():
    assets = _refresh_cache()
    git_assets = [a for a in assets if a.git_status and a.git_status.is_git_repo]
    return {
        "total_repos": len(git_assets),
        "clean": sum(1 for a in git_assets if a.git_status and a.git_status.is_clean),
        "dirty": sum(1 for a in git_assets if a.git_status and not a.git_status.is_clean),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }


@app.get("/api/tags")
async def get_tags():
    tags = list_tags()
    return {
        "tags": {name: info.model_dump(mode="json") for name, info in tags.items()}
    }


@app.post("/api/tags")
async def create_tag(data: dict):
    tag_name = data.get("name") or data.get("tag")
    color = data.get("color", "#6B7280")
    if not tag_name:
        raise HTTPException(400, "Tag name required")

    info = add_tag(tag_name, color=color)
    return info.model_dump(mode="json")


@app.delete("/api/tags/{tag_name}")
async def delete_tag(tag_name: str):
    removed = remove_tag(tag_name)
    if not removed:
        raise HTTPException(404, f"Tag '{tag_name}' not found")
    return {"deleted": True}


@app.post("/api/assets/{name}/tags")
async def add_asset_tags(name: str, data: dict):
    tags = data.get("tags", [])
    for t in tags:
        tag_asset(name, t)
    return {"name": name, "tags": tags}


@app.delete("/api/assets/{name}/tags/{tag_name}")
async def remove_asset_tag(name: str, tag_name: str):
    untag_asset(name, tag_name)
    return {"deleted": True}


@app.get("/api/settings")
async def get_settings():
    from .config import load_settings
    settings = load_settings()
    return settings.model_dump(mode="json")


@app.put("/api/settings")
async def update_settings(data: dict):
    from .config import load_settings, save_settings
    settings = load_settings()
    if "scan_paths" in data:
        settings.scan_paths = data["scan_paths"]
    save_settings(settings)
    _refresh_cache(force=True)
    return settings.model_dump(mode="json")


# ── Serve React frontend (production) ─────────────────────

FRONTEND_DIR = Path(__file__).parent.parent / "frontend" / "dist"


def _try_mount_frontend(app: FastAPI):
    """Mount the React frontend static build if it exists."""
    if not FRONTEND_DIR.exists():
        return

    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="frontend_assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        if full_path.startswith("api/") or full_path.startswith("ws"):
            raise HTTPException(404)
        index = FRONTEND_DIR / "index.html"
        if index.exists():
            return FileResponse(str(index))
        raise HTTPException(404)


_try_mount_frontend(app)
