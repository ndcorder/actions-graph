"""CLI interface for actions-graph using Typer."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import httpx
import typer
from rich.console import Console

from actions_graph import __version__

app = typer.Typer(
    name="actions-graph",
    help="Visualize your GitHub Actions dependency tree.",
    no_args_is_help=True,
)
console = Console()


def _find_workflows(files: list[Path] | None) -> list[Path]:
    """Find workflow files. If none given, search .github/workflows/."""
    if files:
        return [f for f in files if f.exists()]
    default_dir = Path(".github/workflows")
    if default_dir.is_dir():
        return sorted(default_dir.glob("*.yml")) + sorted(default_dir.glob("*.yaml"))
    return []


def _resolve_workflows(
    files: list[Path], depth: int | None = None, no_cache: bool = False
) -> tuple[list, dict, list]:
    """Parse, resolve, and build graph for workflow files. Returns (roots, resolved, graphs)."""
    from actions_graph.cache import Cache
    from actions_graph.github import GitHubClient
    from actions_graph.graph import build_graph
    from actions_graph.parser import parse_workflow_file
    from actions_graph.resolver import Resolver
    from actions_graph.risk import assess_all

    cache = None if no_cache else Cache()
    github = GitHubClient()
    resolver = Resolver(github, cache, max_depth=depth or 10)

    graphs = []
    all_roots = []
    all_resolved: dict = {}

    try:
        for wf in files:
            refs = parse_workflow_file(wf)
            if not refs:
                continue
            resolved = resolver.resolve(refs)
            assess_all(resolved)
            g = build_graph(refs, resolved, workflow_name=wf.name)
            graphs.append(g)
            all_roots.extend(refs)
            all_resolved.update(resolved)
    except httpx.HTTPError as e:
        console.print(f"[red]GitHub API error: {e}[/red]")
        raise typer.Exit(1) from None
    finally:
        if cache:
            cache.close()
        github.close()

    return all_roots, all_resolved, graphs


@app.command()
def tree(
    files: Annotated[list[Path] | None, typer.Argument(help="Workflow files to analyze")] = None,
    depth: Annotated[int | None, typer.Option("--depth", "-d", help="Maximum tree depth")] = None,
    no_cache: Annotated[bool, typer.Option("--no-cache", help="Disable caching")] = False,
) -> None:
    """Show the dependency tree for workflow files."""
    from actions_graph.render import print_tree

    workflows = _find_workflows(files)
    if not workflows:
        console.print("[red]No workflow files found.[/red]")
        raise typer.Exit(1)

    _, _, graphs = _resolve_workflows(workflows, depth, no_cache)
    for g in graphs:
        print_tree(g, console, max_depth=depth)


@app.command()
def export(
    files: Annotated[list[Path] | None, typer.Argument(help="Workflow files to analyze")] = None,
    format: Annotated[
        str, typer.Option("--format", "-f", help="Export format: mermaid, dot, json")
    ] = "mermaid",
    no_cache: Annotated[bool, typer.Option("--no-cache", help="Disable caching")] = False,
) -> None:
    """Export dependency graph in various formats."""
    from actions_graph import export as export_mod

    workflows = _find_workflows(files)
    if not workflows:
        console.print("[red]No workflow files found.[/red]")
        raise typer.Exit(1)

    _, _, graphs = _resolve_workflows(workflows, no_cache=no_cache)

    exporters = {
        "mermaid": export_mod.to_mermaid,
        "dot": export_mod.to_dot,
        "json": export_mod.to_json,
    }
    exporter = exporters.get(format)
    if not exporter:
        console.print(f"[red]Unknown format: {format}. Use mermaid, dot, or json.[/red]")
        raise typer.Exit(1)

    for g in graphs:
        print(exporter(g), end="")


@app.command()
def diff(
    file_a: Annotated[Path, typer.Argument(help="First workflow file")],
    file_b: Annotated[Path, typer.Argument(help="Second workflow file")],
) -> None:
    """Compare two workflow files and show added/removed dependencies."""
    from actions_graph.diff import print_diff

    if not file_a.exists():
        console.print(f"[red]File not found: {file_a}[/red]")
        raise typer.Exit(1)
    if not file_b.exists():
        console.print(f"[red]File not found: {file_b}[/red]")
        raise typer.Exit(1)

    print_diff(file_a, file_b, console)


@app.command()
def audit(
    files: Annotated[list[Path] | None, typer.Argument(help="Workflow files to analyze")] = None,
    no_cache: Annotated[bool, typer.Option("--no-cache", help="Disable caching")] = False,
) -> None:
    """Show dependency tree with risk assessment."""
    from actions_graph.models import RiskLevel
    from actions_graph.render import print_tree

    workflows = _find_workflows(files)
    if not workflows:
        console.print("[red]No workflow files found.[/red]")
        raise typer.Exit(1)

    _, all_resolved, graphs = _resolve_workflows(workflows, no_cache=no_cache)

    for g in graphs:
        print_tree(g, console)

    # Summary
    console.print("\n[bold]Risk Summary:[/bold]")
    counts = {level: 0 for level in RiskLevel}
    for node in all_resolved.values():
        counts[node.risk_level] += 1

    for level in RiskLevel:
        count = counts[level]
        if count > 0:
            style = {
                RiskLevel.LOW: "green",
                RiskLevel.MEDIUM: "yellow",
                RiskLevel.HIGH: "red",
                RiskLevel.CRITICAL: "bold red",
            }.get(level, "white")
            console.print(f"  [{style}]{level.value}: {count}[/{style}]")


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"actions-graph {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version", "-v", help="Show version", callback=_version_callback, is_eager=True
        ),
    ] = False,
) -> None:
    """Visualize your GitHub Actions dependency tree."""
