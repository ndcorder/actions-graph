"""Tests for diff mode."""

from __future__ import annotations

from pathlib import Path

from actions_graph.diff import diff_workflows
from actions_graph.models import ActionRef


class TestDiffWorkflows:
    def test_added_and_removed(self, sample_workflow: Path, sample_workflow_b: Path):
        added, removed = diff_workflows(sample_workflow, sample_workflow_b)
        # sample_workflow has: checkout@v4, setup-python@v5, some-org/custom-action@main
        # sample_workflow_b has: checkout@v4, setup-node@v4, new-org/new-action@v1
        assert ActionRef(owner="actions", repo="setup-node", ref="v4") in added
        assert ActionRef(owner="new-org", repo="new-action", ref="v1") in added
        assert ActionRef(owner="actions", repo="setup-python", ref="v5") in removed
        assert ActionRef(owner="some-org", repo="custom-action", ref="main") in removed

    def test_no_changes(self, sample_workflow: Path):
        added, removed = diff_workflows(sample_workflow, sample_workflow)
        assert added == set()
        assert removed == set()

    def test_common_refs_not_in_diff(self, sample_workflow: Path, sample_workflow_b: Path):
        added, removed = diff_workflows(sample_workflow, sample_workflow_b)
        checkout = ActionRef(owner="actions", repo="checkout", ref="v4")
        assert checkout not in added
        assert checkout not in removed
