"""Rich tree rendering for terminal output."""

from __future__ import annotations

import networkx as nx
from rich.console import Console
from rich.tree import Tree

from actions_graph.models import ActionNode, RiskLevel

RISK_STYLES = {
    RiskLevel.LOW: "green",
    RiskLevel.MEDIUM: "yellow",
    RiskLevel.HIGH: "red",
    RiskLevel.CRITICAL: "bold red",
}


def render_tree(
    graph: nx.DiGraph,
    console: Console | None = None,
    max_depth: int | None = None,
) -> Tree:
    """Render the dependency graph as a Rich Tree."""
    console = console or Console()

    # Find the root node (the one with is_root=True or no predecessors)
    root = _find_root(graph)
    tree = Tree(f"[bold]{root}[/bold]")
    _add_children(graph, root, tree, depth=0, max_depth=max_depth, visited=set())
    return tree


def print_tree(
    graph: nx.DiGraph,
    console: Console | None = None,
    max_depth: int | None = None,
) -> None:
    """Render and print the dependency tree."""
    console = console or Console()
    tree = render_tree(graph, console, max_depth)
    console.print(tree)


def _find_root(graph: nx.DiGraph) -> str:
    """Find the root node of the graph."""
    for node, data in graph.nodes(data=True):
        if data.get("is_root"):
            return node
    # Fallback: node with no predecessors
    for node in graph.nodes():
        if graph.in_degree(node) == 0:
            return node
    # Last resort
    return list(graph.nodes())[0]


def _add_children(
    graph: nx.DiGraph,
    parent: str,
    tree: Tree,
    depth: int,
    max_depth: int | None,
    visited: set[str],
) -> None:
    """Recursively add children to the tree."""
    if max_depth is not None and depth >= max_depth:
        return

    visited.add(parent)

    for child in graph.successors(parent):
        node_data: ActionNode | None = graph.nodes[child].get("node")
        label = _format_node(child, node_data)

        if child in visited:
            tree.add(f"{label} [dim](circular)[/dim]")
            continue

        branch = tree.add(label)
        _add_children(graph, child, branch, depth + 1, max_depth, visited)

    visited.discard(parent)


def _format_node(key: str, node: ActionNode | None) -> str:
    """Format a node label with risk coloring."""
    if node is None:
        return key

    style = RISK_STYLES.get(node.risk_level, "white")
    label = f"[{style}]{key}[/{style}]"

    if node.risk_reasons:
        reasons = ", ".join(node.risk_reasons)
        label += f" [dim]({reasons})[/dim]"

    if node.is_composite:
        label += " [blue][composite][/blue]"

    return label
