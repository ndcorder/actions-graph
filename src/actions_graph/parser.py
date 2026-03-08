"""Parse GitHub Actions workflow YAML files to extract action references."""

from __future__ import annotations

from pathlib import Path

import yaml

from actions_graph.models import ActionRef


def parse_workflow_file(path: Path) -> list[ActionRef]:
    """Parse a workflow YAML file and return all action references."""
    with open(path) as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        return []
    return parse_workflow_data(data)


def parse_workflow_data(data: dict) -> list[ActionRef]:
    """Extract ActionRef objects from parsed workflow data."""
    refs: list[ActionRef] = []
    jobs = data.get("jobs", {})
    if not isinstance(jobs, dict):
        return refs
    for job in jobs.values():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps", [])
        if not isinstance(steps, list):
            continue
        for step in steps:
            if not isinstance(step, dict):
                continue
            uses = step.get("uses")
            if isinstance(uses, str):
                ref = ActionRef.parse(uses)
                if ref is not None and ref not in refs:
                    refs.append(ref)
    return refs


def parse_action_file_data(data: dict) -> tuple[bool, str, list[ActionRef]]:
    """Parse an action.yml to determine if composite and extract child refs.

    Returns (is_composite, description, child_refs).
    """
    if not isinstance(data, dict):
        return False, "", []

    description = data.get("description", "")
    if not isinstance(description, str):
        description = ""

    runs = data.get("runs", {})
    if not isinstance(runs, dict):
        return False, description, []

    is_composite = runs.get("using") == "composite"
    if not is_composite:
        return False, description, []

    child_refs: list[ActionRef] = []
    steps = runs.get("steps", [])
    if not isinstance(steps, list):
        return True, description, []

    for step in steps:
        if not isinstance(step, dict):
            continue
        uses = step.get("uses")
        if isinstance(uses, str):
            ref = ActionRef.parse(uses)
            if ref is not None and ref not in child_refs:
                child_refs.append(ref)

    return True, description, child_refs
