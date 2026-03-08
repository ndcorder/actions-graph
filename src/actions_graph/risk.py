"""Risk assessment for action dependencies."""

from __future__ import annotations

from actions_graph.models import ActionNode, ActionRef, RiskLevel

# Well-known verified GitHub Action creators
VERIFIED_CREATORS = frozenset(
    {
        "actions",
        "github",
        "azure",
        "aws-actions",
        "google-github-actions",
        "docker",
        "hashicorp",
        "gradle",
        "ruby",
        "erlef",
        "haskell-actions",
    }
)

HIGH_DEPTH_THRESHOLD = 3


def assess_risk(node: ActionNode) -> ActionNode:
    """Assess and set risk level for an action node."""
    reasons: list[str] = []

    if not node.ref.is_sha_pinned:
        reasons.append(f"mutable tag: {node.ref.ref}")

    if node.ref.owner not in VERIFIED_CREATORS:
        reasons.append(f"unverified creator: {node.ref.owner}")

    if node.depth > HIGH_DEPTH_THRESHOLD:
        reasons.append(f"high depth: {node.depth}")

    node.risk_reasons = reasons

    if len(reasons) >= 3:
        node.risk_level = RiskLevel.CRITICAL
    elif len(reasons) == 2:
        node.risk_level = RiskLevel.HIGH
    elif len(reasons) == 1:
        node.risk_level = RiskLevel.MEDIUM
    else:
        node.risk_level = RiskLevel.LOW

    return node


def assess_all(resolved: dict[ActionRef, ActionNode]) -> dict[ActionRef, ActionNode]:
    """Assess risk for all resolved nodes."""
    for node in resolved.values():
        assess_risk(node)
    return resolved
