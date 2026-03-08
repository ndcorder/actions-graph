"""Tests for data models."""

from __future__ import annotations

from actions_graph.models import ActionNode, ActionRef, RiskLevel


class TestActionRef:
    def test_parse_simple(self):
        ref = ActionRef.parse("actions/checkout@v4")
        assert ref is not None
        assert ref.owner == "actions"
        assert ref.repo == "checkout"
        assert ref.ref == "v4"
        assert ref.path == ""

    def test_parse_with_path(self):
        ref = ActionRef.parse("github/codeql-action/init@v3")
        assert ref is not None
        assert ref.owner == "github"
        assert ref.repo == "codeql-action"
        assert ref.path == "init"
        assert ref.ref == "v3"

    def test_parse_sha(self):
        sha = "a5ac7e51b41094c92402da3b24376905380afc29"
        ref = ActionRef.parse(f"actions/checkout@{sha}")
        assert ref is not None
        assert ref.ref == sha
        assert ref.is_sha_pinned is True

    def test_parse_tag_not_sha_pinned(self):
        ref = ActionRef.parse("actions/checkout@v4")
        assert ref is not None
        assert ref.is_sha_pinned is False

    def test_parse_local_action_returns_none(self):
        assert ActionRef.parse("./local-action") is None

    def test_parse_docker_returns_none(self):
        assert ActionRef.parse("docker://alpine:latest") is None

    def test_parse_invalid_returns_none(self):
        assert ActionRef.parse("not-valid") is None
        assert ActionRef.parse("") is None

    def test_full_name_simple(self):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        assert ref.full_name == "actions/checkout"

    def test_full_name_with_path(self):
        ref = ActionRef(owner="github", repo="codeql-action", ref="v3", path="init")
        assert ref.full_name == "github/codeql-action/init"

    def test_str(self):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        assert str(ref) == "actions/checkout@v4"

    def test_frozen(self):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        # Frozen dataclass should be hashable
        assert hash(ref) is not None
        s = {ref}
        assert ref in s

    def test_equality(self):
        a = ActionRef(owner="actions", repo="checkout", ref="v4")
        b = ActionRef(owner="actions", repo="checkout", ref="v4")
        assert a == b


class TestActionNode:
    def test_defaults(self):
        ref = ActionRef(owner="a", repo="b", ref="v1")
        node = ActionNode(ref=ref)
        assert node.is_composite is False
        assert node.children == []
        assert node.risk_level == RiskLevel.LOW
        assert node.risk_reasons == []
        assert node.depth == 0


class TestRiskLevel:
    def test_values(self):
        assert RiskLevel.LOW.value == "low"
        assert RiskLevel.CRITICAL.value == "critical"
