"""Build a NetworkX directed graph from resolved action nodes."""

from __future__ import annotations

import networkx as nx

from actions_graph.models import ActionNode, ActionRef


def build_graph(
    roots: list[ActionRef],
    resolved: dict[ActionRef, ActionNode],
    workflow_name: str = "workflow",
) -> nx.DiGraph:
    """Build a directed graph from resolved action nodes.

    Adds a synthetic root node representing the workflow file.
    """
    g = nx.DiGraph()

    # Add synthetic workflow root
    g.add_node(workflow_name, is_root=True)
    for root_ref in roots:
        key = str(root_ref)
        g.add_node(key, ref=root_ref, node=resolved.get(root_ref))
        g.add_edge(workflow_name, key)

    # Add all resolved children
    for ref, node in resolved.items():
        key = str(ref)
        if not g.has_node(key):
            g.add_node(key, ref=ref, node=node)
        for child_ref in node.children:
            child_key = str(child_ref)
            child_node = resolved.get(child_ref)
            if not g.has_node(child_key):
                g.add_node(child_key, ref=child_ref, node=child_node)
            g.add_edge(key, child_key)

    return g
