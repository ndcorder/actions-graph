"""Tests for the recursive resolver."""

from __future__ import annotations

from unittest.mock import MagicMock

import yaml

from actions_graph.models import ActionRef
from actions_graph.resolver import Resolver


class TestResolver:
    def _make_resolver(self, responses: dict[str, str | None]) -> Resolver:
        """Create a resolver with a mock GitHub client."""
        github = MagicMock()

        def fetch_side_effect(ref: ActionRef) -> str | None:
            return responses.get(str(ref))

        github.fetch_action_yaml.side_effect = fetch_side_effect
        return Resolver(github=github, cache=None, max_depth=5)

    def test_resolve_non_composite(self):
        action_yaml = yaml.dump(
            {
                "name": "Test",
                "description": "A JS action",
                "runs": {"using": "node20", "main": "index.js"},
            }
        )
        resolver = self._make_resolver({"actions/checkout@v4": action_yaml})
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        resolved = resolver.resolve([ref])

        assert ref in resolved
        assert resolved[ref].is_composite is False
        assert resolved[ref].children == []

    def test_resolve_composite_with_children(self):
        parent_yaml = yaml.dump(
            {
                "name": "Parent",
                "description": "Composite",
                "runs": {
                    "using": "composite",
                    "steps": [{"uses": "actions/checkout@v4"}, {"run": "echo hi"}],
                },
            }
        )
        child_yaml = yaml.dump(
            {
                "name": "Checkout",
                "runs": {"using": "node20", "main": "index.js"},
            }
        )
        resolver = self._make_resolver(
            {
                "some-org/parent@v1": parent_yaml,
                "actions/checkout@v4": child_yaml,
            }
        )
        parent_ref = ActionRef(owner="some-org", repo="parent", ref="v1")
        resolved = resolver.resolve([parent_ref])

        assert parent_ref in resolved
        assert resolved[parent_ref].is_composite is True
        child_ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        assert child_ref in resolved[parent_ref].children
        assert child_ref in resolved

    def test_resolve_missing_action(self):
        resolver = self._make_resolver({})
        ref = ActionRef(owner="missing", repo="action", ref="v1")
        resolved = resolver.resolve([ref])
        assert ref in resolved
        assert resolved[ref].is_composite is False

    def test_max_depth_limit(self):
        # Create a chain: a -> b -> c -> d, with max_depth=2
        yamls = {}
        for name, child in [("a", "b"), ("b", "c"), ("c", "d")]:
            yamls[f"org/{name}@v1"] = yaml.dump(
                {
                    "name": name,
                    "runs": {
                        "using": "composite",
                        "steps": [{"uses": f"org/{child}@v1"}],
                    },
                }
            )
        yamls["org/d@v1"] = yaml.dump(
            {
                "name": "d",
                "runs": {"using": "node20", "main": "index.js"},
            }
        )

        github = MagicMock()
        github.fetch_action_yaml.side_effect = lambda ref: yamls.get(str(ref))
        resolver = Resolver(github=github, cache=None, max_depth=2)

        ref_a = ActionRef(owner="org", repo="a", ref="v1")
        resolved = resolver.resolve([ref_a])

        # a (depth=0) -> b (depth=1) resolved, c (depth=2) not resolved further
        assert ActionRef(owner="org", repo="a", ref="v1") in resolved
        assert ActionRef(owner="org", repo="b", ref="v1") in resolved

    def test_handles_cycles(self):
        # a -> b -> a (cycle)
        a_yaml = yaml.dump(
            {
                "name": "a",
                "runs": {"using": "composite", "steps": [{"uses": "org/b@v1"}]},
            }
        )
        b_yaml = yaml.dump(
            {
                "name": "b",
                "runs": {"using": "composite", "steps": [{"uses": "org/a@v1"}]},
            }
        )
        resolver = self._make_resolver({"org/a@v1": a_yaml, "org/b@v1": b_yaml})
        ref = ActionRef(owner="org", repo="a", ref="v1")
        # Should not infinite loop
        resolved = resolver.resolve([ref])
        assert ActionRef(owner="org", repo="a", ref="v1") in resolved
        assert ActionRef(owner="org", repo="b", ref="v1") in resolved

    def test_malformed_yaml_does_not_crash(self):
        resolver = self._make_resolver({"org/bad@v1": "{{invalid: yaml: [["})
        ref = ActionRef(owner="org", repo="bad", ref="v1")
        resolved = resolver.resolve([ref])
        assert ref in resolved
        assert resolved[ref].is_composite is False
