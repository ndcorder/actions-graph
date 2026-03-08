"""Recursive resolver for composite action dependencies."""

from __future__ import annotations

import yaml

from actions_graph.cache import Cache
from actions_graph.github import GitHubClient
from actions_graph.models import ActionNode, ActionRef
from actions_graph.parser import parse_action_file_data

DEFAULT_MAX_DEPTH = 10


class Resolver:
    """Recursively resolve composite action dependencies."""

    def __init__(
        self,
        github: GitHubClient,
        cache: Cache | None = None,
        max_depth: int = DEFAULT_MAX_DEPTH,
    ) -> None:
        self.github = github
        self.cache = cache
        self.max_depth = max_depth
        self._resolved: dict[ActionRef, ActionNode] = {}

    def resolve(self, refs: list[ActionRef]) -> dict[ActionRef, ActionNode]:
        """Resolve a list of action refs recursively.

        Returns a dict mapping each ActionRef to its resolved ActionNode.
        """
        for ref in refs:
            self._resolve_one(ref, depth=0)
        return dict(self._resolved)

    def _resolve_one(self, ref: ActionRef, depth: int) -> ActionNode:
        """Resolve a single action ref."""
        if ref in self._resolved:
            return self._resolved[ref]

        node = ActionNode(ref=ref, depth=depth)
        # Register early to handle cycles
        self._resolved[ref] = node

        if depth >= self.max_depth:
            return node

        yaml_content = self._fetch_yaml(ref)
        if yaml_content is None:
            return node

        try:
            data = yaml.safe_load(yaml_content)
        except yaml.YAMLError:
            return node
        is_composite, description, child_refs = parse_action_file_data(data)
        node.is_composite = is_composite
        node.description = description
        node.children = child_refs

        if is_composite:
            for child_ref in child_refs:
                self._resolve_one(child_ref, depth=depth + 1)

        return node

    def _fetch_yaml(self, ref: ActionRef) -> str | None:
        """Fetch action YAML, checking cache first."""
        if self.cache:
            cached = self.cache.get(ref)
            if cached is not None:
                return cached

        content = self.github.fetch_action_yaml(ref)
        if content is not None and self.cache:
            self.cache.put(ref, content)
        return content
