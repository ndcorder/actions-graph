"""Tests for export formats."""

from __future__ import annotations

import json

import networkx as nx

from actions_graph.export import to_dot, to_json, to_mermaid
from actions_graph.models import ActionNode, ActionRef, RiskLevel


def _make_simple_graph() -> nx.DiGraph:
    """Create a simple test graph."""
    g = nx.DiGraph()
    ref_a = ActionRef(owner="actions", repo="checkout", ref="v4")
    ref_b = ActionRef(owner="actions", repo="setup-python", ref="v5")
    node_a = ActionNode(ref=ref_a, risk_level=RiskLevel.MEDIUM, risk_reasons=["mutable tag: v4"])
    node_b = ActionNode(ref=ref_b, risk_level=RiskLevel.MEDIUM, risk_reasons=["mutable tag: v5"])

    g.add_node("ci.yml", is_root=True)
    g.add_node(str(ref_a), ref=ref_a, node=node_a)
    g.add_node(str(ref_b), ref=ref_b, node=node_b)
    g.add_edge("ci.yml", str(ref_a))
    g.add_edge("ci.yml", str(ref_b))
    return g


class TestMermaid:
    def test_basic_output(self):
        g = _make_simple_graph()
        result = to_mermaid(g)
        assert result.startswith("graph LR")
        assert "-->" in result

    def test_contains_nodes(self):
        g = _make_simple_graph()
        result = to_mermaid(g)
        # Node labels should be present (escaped)
        assert "ci.yml" in result
        assert "actions" in result


class TestDot:
    def test_basic_output(self):
        g = _make_simple_graph()
        result = to_dot(g)
        assert "digraph" in result
        assert "->" in result

    def test_contains_nodes(self):
        g = _make_simple_graph()
        result = to_dot(g)
        assert "ci.yml" in result


class TestJson:
    def test_valid_json(self):
        g = _make_simple_graph()
        result = to_json(g)
        data = json.loads(result)
        assert "nodes" in data
        assert "edges" in data

    def test_node_count(self):
        g = _make_simple_graph()
        data = json.loads(to_json(g))
        assert len(data["nodes"]) == 3

    def test_edge_count(self):
        g = _make_simple_graph()
        data = json.loads(to_json(g))
        assert len(data["edges"]) == 2

    def test_node_metadata(self):
        g = _make_simple_graph()
        data = json.loads(to_json(g))
        action_nodes = [n for n in data["nodes"] if n.get("risk_level")]
        assert len(action_nodes) == 2
        assert all(n["risk_level"] == "medium" for n in action_nodes)
