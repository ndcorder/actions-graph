"""Data models for actions-graph."""

from __future__ import annotations

import enum
import re
from dataclasses import dataclass, field


class RiskLevel(enum.Enum):
    """Risk level for an action dependency."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class ActionRef:
    """Reference to a GitHub Action (owner/repo@ref or owner/repo/path@ref)."""

    owner: str
    repo: str
    ref: str
    path: str = ""

    # Pattern: owner/repo(/path)?@ref
    _PATTERN = re.compile(r"^([^/]+)/([^/@]+)(?:/([^@]+))?@(.+)$")

    @classmethod
    def parse(cls, uses: str) -> ActionRef | None:
        """Parse a `uses:` string into an ActionRef. Returns None for local actions."""
        uses = uses.strip()
        if uses.startswith("./") or uses.startswith("docker://"):
            return None
        m = cls._PATTERN.match(uses)
        if not m:
            return None
        return cls(owner=m.group(1), repo=m.group(2), ref=m.group(4), path=m.group(3) or "")

    @property
    def full_name(self) -> str:
        """Return owner/repo or owner/repo/path."""
        if self.path:
            return f"{self.owner}/{self.repo}/{self.path}"
        return f"{self.owner}/{self.repo}"

    @property
    def is_sha_pinned(self) -> bool:
        """Check if ref is a full SHA (40 hex chars)."""
        return bool(re.fullmatch(r"[0-9a-f]{40}", self.ref))

    def __str__(self) -> str:
        return f"{self.full_name}@{self.ref}"


@dataclass
class ActionNode:
    """A resolved action node with metadata."""

    ref: ActionRef
    is_composite: bool = False
    description: str = ""
    children: list[ActionRef] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW
    risk_reasons: list[str] = field(default_factory=list)
    depth: int = 0
