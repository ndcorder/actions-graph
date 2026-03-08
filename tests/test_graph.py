"""Tests for graph building."""

from __future__ import annotations

from actions_graph.graph import build_graph
from actions_graph.models import ActionNode, ActionRef


class TestBuildGraph:
    def test_basic_graph(self):
        ref_a = ActionRef(owner="actions", repo="checkout", ref="v4")
        ref_b = ActionRef(owner="actions", repo="setup-python", ref="v5")
        resolved = {
            ref_a: ActionNode(ref=ref_a),
            ref_b: ActionNode(ref=ref_b),
        }
        g = build_graph([ref_a, ref_b], resolved, workflow_name="ci.yml")

        assert g.has_node("ci.yml")
        assert g.has_node("actions/checkout@v4")
        assert g.has_node("actions/setup-python@v5")
        assert g.has_edge("ci.yml", "actions/checkout@v4")
        assert g.has_edge("ci.yml", "actions/setup-python@v5")

    def test_composite_children(self):
        ref_parent = ActionRef(owner="org", repo="parent", ref="v1")
        ref_child = ActionRef(owner="actions", repo="checkout", ref="v4")
        resolved = {
            ref_parent: ActionNode(ref=ref_parent, is_composite=True, children=[ref_child]),
            ref_child: ActionNode(ref=ref_child),
        }
        g = build_graph([ref_parent], resolved, workflow_name="ci.yml")

        assert g.has_edge("org/parent@v1", "actions/checkout@v4")

    def test_root_has_is_root_attr(self):
        g = build_graph([], {}, workflow_name="test.yml")
        assert g.nodes["test.yml"]["is_root"] is True
