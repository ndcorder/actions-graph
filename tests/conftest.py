"""Shared test fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def sample_workflow(tmp_path: Path) -> Path:
    """Create a sample workflow YAML file."""
    wf = tmp_path / "ci.yml"
    wf.write_text(
        """
name: CI
on: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - uses: some-org/custom-action@main
      - run: echo "hello"
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ./local-action
"""
    )
    return wf


@pytest.fixture
def sample_workflow_b(tmp_path: Path) -> Path:
    """Create a second workflow YAML file for diff testing."""
    wf = tmp_path / "ci-b.yml"
    wf.write_text(
        """
name: CI
on: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - uses: new-org/new-action@v1
"""
    )
    return wf
