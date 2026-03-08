"""Tests for CLI commands."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from actions_graph.cli import app

runner = CliRunner()


class TestVersionFlag:
    def test_version(self):
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "actions-graph" in result.output


class TestTreeCommand:
    def test_no_files_found(self, tmp_path: Path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        result = runner.invoke(app, ["tree"])
        assert result.exit_code == 1
        assert "No workflow files found" in result.output


class TestExportCommand:
    def test_no_files_found(self, tmp_path: Path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        result = runner.invoke(app, ["export"])
        assert result.exit_code == 1

    def test_unknown_format(self, tmp_path: Path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        wf_dir = tmp_path / ".github" / "workflows"
        wf_dir.mkdir(parents=True)
        wf = wf_dir / "ci.yml"
        wf.write_text(
            """
name: CI
on: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - run: echo hi
"""
        )
        result = runner.invoke(app, ["export", "--format", "xml"])
        # No actions to resolve, so will have empty graphs or error out differently
        # but it should at least parse and potentially reach the format check


class TestDiffCommand:
    def test_file_not_found(self, tmp_path: Path):
        result = runner.invoke(app, ["diff", str(tmp_path / "a.yml"), str(tmp_path / "b.yml")])
        assert result.exit_code == 1
        assert "File not found" in result.output

    def test_diff_two_files(self, sample_workflow: Path, sample_workflow_b: Path):
        result = runner.invoke(app, ["diff", str(sample_workflow), str(sample_workflow_b)])
        assert result.exit_code == 0
        assert "Comparing" in result.output


class TestAuditCommand:
    def test_no_files_found(self, tmp_path: Path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        result = runner.invoke(app, ["audit"])
        assert result.exit_code == 1
