"""Diff mode: compare two workflow files and show added/removed dependencies."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from actions_graph.models import ActionRef
from actions_graph.parser import parse_workflow_file


def diff_workflows(file_a: Path, file_b: Path) -> tuple[set[ActionRef], set[ActionRef]]:
    """Compare two workflow files and return (added, removed) action refs."""
    refs_a = set(parse_workflow_file(file_a))
    refs_b = set(parse_workflow_file(file_b))
    added = refs_b - refs_a
    removed = refs_a - refs_b
    return added, removed


def print_diff(
    file_a: Path,
    file_b: Path,
    console: Console | None = None,
) -> None:
    """Print a colored diff of action dependencies between two workflow files."""
    console = console or Console()
    added, removed = diff_workflows(file_a, file_b)

    console.print(f"\n[bold]Comparing:[/bold] {file_a.name} → {file_b.name}\n")

    if not added and not removed:
        console.print("[green]No dependency changes.[/green]")
        return

    if removed:
        console.print("[bold red]Removed:[/bold red]")
        for ref in sorted(removed, key=str):
            console.print(f"  [red]- {ref}[/red]")

    if added:
        console.print("[bold green]Added:[/bold green]")
        for ref in sorted(added, key=str):
            console.print(f"  [green]+ {ref}[/green]")

    console.print()
