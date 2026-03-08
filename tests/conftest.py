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


@pytest.fixture
def composite_action_yaml() -> str:
    """Raw YAML for a composite action."""
    return """
name: My Composite Action
description: A composite action that uses other actions
runs:
  using: composite
  steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-python@v5
    - run: echo "composite step"
"""


@pytest.fixture
def non_composite_action_yaml() -> str:
    """Raw YAML for a non-composite (JavaScript) action."""
    return """
name: My JS Action
description: A JavaScript action
runs:
  using: node20
  main: index.js
"""


@pytest.fixture
def sha_pinned_ref() -> str:
    return "actions/checkout@a5ac7e51b41094c92402da3b24376905380afc29"


@pytest.fixture
def tag_ref() -> str:
    return "actions/checkout@v4"
