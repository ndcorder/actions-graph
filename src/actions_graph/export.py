"""Export dependency graph to Mermaid, DOT, and JSON formats."""

from __future__ import annotations

import json
import re

import networkx as nx
import pydot

from actions_graph.models import ActionNode, RiskLevel

RISK_COLORS = {
    RiskLevel.LOW: "#2ea44f",
    RiskLevel.MEDIUM: "#d29922",
    RiskLevel.HIGH: "#cf222e",
    RiskLevel.CRITICAL: "#8b0000",
}


def to_mermaid(graph: nx.DiGraph) -> str:
    """Export graph as a Mermaid flowchart string."""
    lines = ["graph LR"]
    node_ids: dict[str, str] = {}

    for i, node in enumerate(graph.nodes()):
        node_id = f"N{i}"
        node_ids[node] = node_id
        safe_label = _mermaid_escape(node)
        node_data: ActionNode | None = graph.nodes[node].get("node")
        if node_data and node_data.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            lines.append(f"    {node_id}[/{safe_label}\\]")
        else:
            lines.append(f"    {node_id}[{safe_label}]")

    for u, v in graph.edges():
        lines.append(f"    {node_ids[u]} --> {node_ids[v]}")

    # Style high-risk nodes
    for node in graph.nodes():
        node_data = graph.nodes[node].get("node")
        if isinstance(node_data, ActionNode) and node_data.risk_level != RiskLevel.LOW:
            color = RISK_COLORS.get(node_data.risk_level, "#ffffff")
            nid = node_ids[node]
            lines.append(f"    style {nid} fill:{color},color:#fff")

    return "\n".join(lines) + "\n"


def to_dot(graph: nx.DiGraph) -> str:
    """Export graph as DOT format string using pydot."""
    dot = pydot.Dot(graph_type="digraph", rankdir="LR")
    dot.set_name("actions_graph")

    for node in graph.nodes():
        node_data: ActionNode | None = graph.nodes[node].get("node")
        attrs: dict[str, str] = {"label": node, "shape": "box"}
        if node_data and node_data.risk_level != RiskLevel.LOW:
            color = RISK_COLORS.get(node_data.risk_level, "#ffffff")
            attrs["fillcolor"] = color
            attrs["style"] = "filled"
            attrs["fontcolor"] = "white"
        if graph.nodes[node].get("is_root"):
            attrs["shape"] = "doubleoctagon"
        dot.add_node(pydot.Node(node, **attrs))

    for u, v in graph.edges():
        dot.add_edge(pydot.Edge(u, v))

    return dot.to_string()


def to_json(graph: nx.DiGraph) -> str:
    """Export graph as JSON adjacency list with metadata."""
    data: dict[str, object] = {
        "nodes": [],
        "edges": [],
    }

    nodes_list: list[dict[str, object]] = []
    for node in graph.nodes():
        node_info: dict[str, object] = {"id": node}
        node_data: ActionNode | None = graph.nodes[node].get("node")
        if node_data:
            node_info["is_composite"] = node_data.is_composite
            node_info["risk_level"] = node_data.risk_level.value
            node_info["risk_reasons"] = node_data.risk_reasons
            node_info["depth"] = node_data.depth
            node_info["description"] = node_data.description
        if graph.nodes[node].get("is_root"):
            node_info["is_root"] = True
        nodes_list.append(node_info)
    data["nodes"] = nodes_list

    edges_list: list[dict[str, str]] = []
    for u, v in graph.edges():
        edges_list.append({"source": u, "target": v})
    data["edges"] = edges_list

    return json.dumps(data, indent=2) + "\n"


def _mermaid_escape(text: str) -> str:
    """Escape special Mermaid characters in node labels."""
    # Replace characters that break Mermaid syntax
    text = re.sub(r'["\[\]{}()|<>]', "_", text)
    return text
