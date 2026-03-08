"""Tests for workflow and action YAML parsing."""

from __future__ import annotations

from pathlib import Path

from actions_graph.models import ActionRef
from actions_graph.parser import parse_action_file_data, parse_workflow_data, parse_workflow_file


class TestParseWorkflowFile:
    def test_parse_basic_workflow(self, sample_workflow: Path):
        refs = parse_workflow_file(sample_workflow)
        assert len(refs) == 3
        assert ActionRef(owner="actions", repo="checkout", ref="v4") in refs
        assert ActionRef(owner="actions", repo="setup-python", ref="v5") in refs
        assert ActionRef(owner="some-org", repo="custom-action", ref="main") in refs

    def test_skips_local_actions(self, sample_workflow: Path):
        refs = parse_workflow_file(sample_workflow)
        # ./local-action should be skipped
        for ref in refs:
            assert not str(ref).startswith("./")

    def test_deduplicates_refs(self, sample_workflow: Path):
        # actions/checkout@v4 appears in both jobs but should only be listed once
        refs = parse_workflow_file(sample_workflow)
        checkout_refs = [r for r in refs if r.repo == "checkout"]
        assert len(checkout_refs) == 1

    def test_empty_file(self, tmp_path: Path):
        wf = tmp_path / "empty.yml"
        wf.write_text("")
        refs = parse_workflow_file(wf)
        assert refs == []

    def test_no_jobs(self, tmp_path: Path):
        wf = tmp_path / "no-jobs.yml"
        wf.write_text("name: Test\non: push\n")
        refs = parse_workflow_file(wf)
        assert refs == []


class TestParseWorkflowData:
    def test_parse_dict(self):
        data = {
            "jobs": {
                "build": {
                    "steps": [
                        {"uses": "actions/checkout@v4"},
                        {"run": "echo hi"},
                    ]
                }
            }
        }
        refs = parse_workflow_data(data)
        assert len(refs) == 1
        assert refs[0].owner == "actions"

    def test_invalid_jobs_type(self):
        assert parse_workflow_data({"jobs": "not a dict"}) == []

    def test_invalid_steps_type(self):
        assert parse_workflow_data({"jobs": {"build": {"steps": "not a list"}}}) == []


class TestParseActionFileData:
    def test_composite_action(self):
        data = {
            "name": "Test",
            "description": "A test action",
            "runs": {
                "using": "composite",
                "steps": [
                    {"uses": "actions/checkout@v4"},
                    {"run": "echo hi"},
                ],
            },
        }
        is_composite, desc, refs = parse_action_file_data(data)
        assert is_composite is True
        assert desc == "A test action"
        assert len(refs) == 1

    def test_non_composite_action(self):
        data = {
            "name": "Test",
            "description": "JS action",
            "runs": {"using": "node20", "main": "index.js"},
        }
        is_composite, desc, refs = parse_action_file_data(data)
        assert is_composite is False
        assert desc == "JS action"
        assert refs == []

    def test_invalid_data(self):
        is_composite, desc, refs = parse_action_file_data({})
        assert is_composite is False
        assert refs == []

    def test_not_a_dict(self):
        is_composite, desc, refs = parse_action_file_data("not a dict")  # type: ignore[arg-type]
        assert is_composite is False
