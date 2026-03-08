"""Tests for risk assessment."""

from __future__ import annotations

from actions_graph.models import ActionNode, ActionRef, RiskLevel
from actions_graph.risk import assess_all, assess_risk


class TestAssessRisk:
    def test_sha_pinned_verified_low_depth(self):
        sha = "a5ac7e51b41094c92402da3b24376905380afc29"
        ref = ActionRef(owner="actions", repo="checkout", ref=sha)
        node = ActionNode(ref=ref, depth=0)
        assess_risk(node)
        assert node.risk_level == RiskLevel.LOW
        assert node.risk_reasons == []

    def test_mutable_tag(self):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        node = ActionNode(ref=ref, depth=0)
        assess_risk(node)
        assert node.risk_level == RiskLevel.MEDIUM
        assert any("mutable tag" in r for r in node.risk_reasons)

    def test_unverified_creator(self):
        sha = "a5ac7e51b41094c92402da3b24376905380afc29"
        ref = ActionRef(owner="random-user", repo="action", ref=sha)
        node = ActionNode(ref=ref, depth=0)
        assess_risk(node)
        assert any("unverified creator" in r for r in node.risk_reasons)

    def test_high_depth(self):
        sha = "a5ac7e51b41094c92402da3b24376905380afc29"
        ref = ActionRef(owner="actions", repo="checkout", ref=sha)
        node = ActionNode(ref=ref, depth=5)
        assess_risk(node)
        assert any("high depth" in r for r in node.risk_reasons)

    def test_multiple_risks_high(self):
        ref = ActionRef(owner="unknown", repo="action", ref="main")
        node = ActionNode(ref=ref, depth=0)
        assess_risk(node)
        # mutable tag + unverified creator = HIGH
        assert node.risk_level == RiskLevel.HIGH

    def test_all_risks_critical(self):
        ref = ActionRef(owner="unknown", repo="action", ref="main")
        node = ActionNode(ref=ref, depth=5)
        assess_risk(node)
        assert node.risk_level == RiskLevel.CRITICAL

    def test_assess_all(self):
        ref_a = ActionRef(owner="actions", repo="checkout", ref="v4")
        ref_b = ActionRef(owner="unknown", repo="thing", ref="main")
        resolved = {
            ref_a: ActionNode(ref=ref_a),
            ref_b: ActionNode(ref=ref_b),
        }
        assess_all(resolved)
        assert resolved[ref_a].risk_level == RiskLevel.MEDIUM
        assert resolved[ref_b].risk_level == RiskLevel.HIGH
