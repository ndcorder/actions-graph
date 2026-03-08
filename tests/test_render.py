"""Tests for Rich tree rendering."""

from __future__ import annotations

import networkx as nx
from rich.console import Console

from actions_graph.models import ActionNode, ActionRef, RiskLevel
from actions_graph.render import render_tree


def _make_graph() -> nx.DiGraph:
    g = nx.DiGraph()
    ref = ActionRef(owner="actions", repo="checkout", ref="v4")
    node = ActionNode(ref=ref, risk_level=RiskLevel.MEDIUM, risk_reasons=["mutable tag: v4"])

    g.add_node("ci.yml", is_root=True)
    g.add_node(str(ref), ref=ref, node=node)
    g.add_edge("ci.yml", str(ref))
    return g


class TestRenderTree:
    def test_returns_tree(self):
        g = _make_graph()
        tree = render_tree(g)
        assert tree is not None
        assert tree.label == "[bold]ci.yml[/bold]"

    def test_max_depth(self):
        g = nx.DiGraph()
        g.add_node("root", is_root=True)
        g.add_edge("root", "a")
        g.add_edge("a", "b")
        g.add_edge("b", "c")

        tree = render_tree(g, max_depth=1)
        # Should render but limit depth
        console = Console(file=None, force_terminal=True, width=200)
        with console.capture() as cap:
            console.print(tree)
        output = cap.get()
        assert "root" in output
        assert "a" in output
        # b should not appear at depth limit 1
        assert "c" not in output
