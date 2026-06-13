"""Typer CLI for skill-manager."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.markdown import Markdown as RichMarkdown
from rich.panel import Panel
from rich.tree import Tree

from .catalog import add_tag, get_asset_tags, list_tags, remove_tag, tag_asset, untag_asset
from .gitter import check_git, invalidate_cache
from .models import Asset, AssetType
from .scanner import scan_all_with_details

app = typer.Typer(
    name="skill-manager",
    help="Unified management for Claude Code skills and local projects",
    no_args_is_help=True,
)
console = Console()

TYPE_EMOJI = {
    AssetType.PROJECT: "📦",
    AssetType.GLOBAL_SKILL: "🔧",
    AssetType.PROJECT_SKILL: "🔩",
    AssetType.BUILTIN_SKILL: "⚙️",
}


def _get_assets() -> list[Asset]:
    assets = scan_all_with_details()
    # Apply user tags
    tags = list_tags()
    for asset in assets:
        for tag_name, tag_info in tags.items():
            if asset.name in tag_info.assets:
                asset.tags.append(tag_name)
    return assets


def _type_filter(value: Optional[str]) -> Optional[AssetType]:
    if not value:
        return None
    mapping = {
        "project": AssetType.PROJECT,
        "skill": AssetType.GLOBAL_SKILL,
        "project-skill": AssetType.PROJECT_SKILL,
        "builtin": AssetType.BUILTIN_SKILL,
        "all": None,
    }
    return mapping.get(value.lower())


@app.command(name="list")
def list_assets(
    type: Optional[str] = typer.Option(None, "--type", "-t", help="Filter by type: project, skill, builtin"),
    tag: Optional[str] = typer.Option(None, "--tag", "-g", help="Filter by tag"),
    search: Optional[str] = typer.Option(None, "--search", "-s", help="Filter by name/description"),
):
    """List all discovered skills and projects."""
    assets = _get_assets()
    type_filter = _type_filter(type)

    # Apply filters
    filtered = []
    for a in assets:
        if type_filter and a.type != type_filter:
            continue
        if tag and tag not in a.tags:
            continue
        if search and search.lower() not in a.name.lower() and search.lower() not in a.description.lower():
            continue
        filtered.append(a)

    if not filtered:
        console.print("[yellow]No assets found matching the filters.[/yellow]")
        raise typer.Exit()

    # Build table
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Type", width=8)
    table.add_column("Name", width=28)
    table.add_column("Description", width=60)
    table.add_column("Tags", width=20)
    table.add_column("Git", width=6)

    for a in sorted(filtered, key=lambda x: (x.type.value, x.name)):
        emoji = TYPE_EMOJI.get(a.type, " ")
        git_status = ""
        if a.git_status and a.git_status.is_git_repo:
            if a.git_status.is_clean:
                git_status = "✓"
            elif a.git_status.uncommitted_files > 0:
                git_status = f"[yellow]~{a.git_status.uncommitted_files}[/yellow]"
            if a.git_status.ahead > 0:
                git_status += f" ↑{a.git_status.ahead}"
            if a.git_status.behind > 0:
                git_status += f" [red]↓{a.git_status.behind}[/red]"
        else:
            git_status = "—"

        tags_str = ", ".join(a.tags[:3]) if a.tags else ""
        desc = a.description[:80].replace("\n", " ")

        table.add_row(
            f"{emoji} {a.type.value[:6]}",
            a.name,
            desc[:60],
            tags_str,
            git_status,
        )

    console.print(f"\n[bold]Total: {len(filtered)} assets[/bold]")
    console.print(table)


@app.command()
def show(
    name: str = typer.Argument(..., help="Asset name"),
):
    """Show detailed information for an asset."""
    assets = _get_assets()
    asset = next((a for a in assets if a.name == name), None)
    if not asset:
        console.print(f"[red]Asset '{name}' not found.[/red]")
        raise typer.Exit(1)

    # Header
    emoji = TYPE_EMOJI.get(asset.type, " ")
    console.print(f"\n[bold cyan]{emoji} {asset.name}[/bold cyan]")
    console.print(f"  Type: {asset.type.value}")
    console.print(f"  Path: {asset.path}")
    if asset.description:
        console.print(f"  Description: {asset.description[:200]}")

    # Tags
    if asset.tags:
        console.print(f"  Tags: {', '.join(asset.tags)}")

    # Skill-specific
    if asset.skill_metadata:
        sm = asset.skill_metadata
        console.print(f"\n[bold]Skill Metadata:[/bold]")
        if sm.version:
            console.print(f"  Version: {sm.version}")
        if sm.author:
            console.print(f"  Author: {sm.author}")
        if sm.framework:
            console.print(f"  Framework: {sm.framework}")
        if sm.triggers:
            console.print(f"  Triggers: {', '.join(sm.triggers[:5])}")
        if sm.topics:
            console.print(f"  Topics: {', '.join(sm.topics)}")

    # Project-specific
    if asset.project_type:
        console.print(f"\n[bold]Project Info:[/bold]")
        console.print(f"  Type: {asset.project_type.value}")
        if asset.project_skills:
            console.print(f"  Skills: {', '.join(asset.project_skills)}")
        if asset.has_readme:
            console.print(f"  README: ✓")

    if asset.parent_project:
        console.print(f"  Parent Project: {asset.parent_project}")

    # File info
    console.print(f"\n  Files: {asset.file_count}")
    if asset.directory_size > 0:
        size_str = format_size(asset.directory_size)
        console.print(f"  Size: {size_str}")

    # Git status
    if asset.git_status and asset.git_status.is_git_repo:
        gs = asset.git_status
        color = "green" if gs.is_clean else "yellow"
        console.print(f"\n[bold]Git Status:[/bold] [{color}]{'✓ clean' if gs.is_clean else f'⚠ {gs.uncommitted_files} dirty'}[/{color}]")
        if gs.branch:
            console.print(f"  Branch: {gs.branch}")
        if gs.ahead > 0 or gs.behind > 0:
            console.print(f"  Ahead: {gs.ahead}, Behind: {gs.behind}")
        if gs.last_commit_message:
            console.print(f"  Last commit: {gs.last_commit_message[:60]}")
        if gs.last_commit_time:
            console.print(f"  At: {gs.last_commit_time}")
    else:
        console.print("\n  Git: —")


def format_size(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}TB"


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query"),
    max_results: int = typer.Option(20, "--max", "-m"),
):
    """Full-text search across all asset files."""
    from .searcher import search_assets

    results = search_assets(query, max_results=max_results)
    if not results:
        console.print("[yellow]No results found.[/yellow]")
        raise typer.Exit()

    console.print(f"\n[bold]Search results for '{query}':[/bold] {len(results)} matches\n")
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Asset", width=24)
    table.add_column("File", width=30)
    table.add_column("Line", width=5)
    table.add_column("Snippet", width=70)

    for r in results:
        fname = r.file_path.split("/")[-1]
        table.add_row(r.asset_name, f"{fname}", str(r.line), r.snippet[:70])

    console.print(table)


TAG_COLORS = [
    "#3B82F6", "#10B981", "#8B5CF6", "#F59E0B",
    "#EF4444", "#EC4899", "#06B6D4", "#84CC16",
]


@app.command()
def tag(
    asset_name: Optional[str] = typer.Argument(None, help="Asset name"),
    add: Optional[list[str]] = typer.Option(None, "--add", "-a", help="Tag(s) to add"),
    remove: Optional[list[str]] = typer.Option(None, "--remove", "-r", help="Tag(s) to remove"),
    list_all: bool = typer.Option(False, "--list", "-l", help="List all tags"),
    color: Optional[str] = typer.Option(None, "--color", "-c", help="Tag color (hex)"),
):
    """Manage tags for assets."""
    if list_all:
        tags = list_tags()
        if not tags:
            console.print("[yellow]No tags defined.[/yellow]")
            return
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Tag", width=20)
        table.add_column("Color", width=10)
        table.add_column("Assets", width=60)
        for name, info in sorted(tags.items()):
            assets_str = ", ".join(info.assets[:10])
            table.add_row(name, info.color, assets_str)
        console.print("\n[bold]Tags:[/bold]")
        console.print(table)
        return

    if not asset_name:
        console.print("[red]Asset name is required.[/red]")
        raise typer.Exit(1)

    if add:
        for t in add:
            # Create tag with color if provided
            if color:
                from .catalog import add_tag as create_tag
                create_tag(t, color=color)
            tag_asset(asset_name, t)
            console.print(f"[green]✓[/green] Tagged '{asset_name}' with '{t}'")

    if remove:
        for t in remove:
            untag_asset(asset_name, t)
            console.print(f"[green]✓[/green] Removed tag '{t}' from '{asset_name}'")

    # Show current tags for the asset
    asset_tags = get_asset_tags(asset_name)
    if asset_tags:
        console.print(f"\nCurrent tags for '{asset_name}':")
        for t in asset_tags:
            console.print(f"  • {t.name} ({t.color})")


@app.command()
def status():
    """Show git status for all git-managed assets."""
    assets = _get_assets()
    git_assets = [a for a in assets if a.git_status and a.git_status.is_git_repo]
    git_assets.sort(key=lambda a: (0 if a.git_status and a.git_status.is_clean else 1, a.name))

    clean_count = sum(1 for a in git_assets if a.git_status and a.git_status.is_clean)
    dirty_count = len(git_assets) - clean_count

    console.print(f"\n[bold]Git Status Overview[/bold] ({len(git_assets)} repos, {clean_count} ✓ / {dirty_count} ⚠)\n")

    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Status", width=8)
    table.add_column("Name", width=28)
    table.add_column("Branch", width=16)
    table.add_column("Uncommitted", width=12)
    table.add_column("Ahead/Behind", width=14)
    table.add_column("Last Commit", width=50)

    for a in git_assets:
        gs = a.git_status
        if not gs:
            continue
        status_str = "✓" if gs.is_clean else "[yellow]⚠[/yellow]"
        branch = gs.branch or "—"
        dirty = str(gs.uncommitted_files) if gs.uncommitted_files > 0 else "—"
        ahead_behind = ""
        if gs.ahead > 0:
            ahead_behind += f"↑{gs.ahead}"
        if gs.behind > 0:
            ahead_behind += f"[red]↓{gs.behind}[/red]"
        ahead_behind = ahead_behind or "—"
        last = gs.last_commit_message or "—"

        table.add_row(status_str, a.name, branch, dirty, ahead_behind, last[:50])

    console.print(table)


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", "-h"),
    port: int = typer.Option(8181, "--port", "-p"),
    reload: bool = typer.Option(False, "--reload"),
):
    """Start the web dashboard server."""
    console.print("[bold]Starting Skill Manager Web Dashboard...[/bold]")
    console.print(f"  Server: http://{host}:{port}")
    console.print(f"  API:    http://{host}:{port}/api/health")

    import uvicorn
    uvicorn.run(
        "skill_manager.server:app",
        host=host,
        port=port,
        reload=reload,
    )


def main():
    app()
