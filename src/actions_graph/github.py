"""GitHub API client for fetching action metadata."""

from __future__ import annotations

import os

import httpx

from actions_graph.models import ActionRef


class GitHubClient:
    """Fetch action.yml files from GitHub."""

    def __init__(self, token: str | None = None) -> None:
        self.token = token or os.environ.get("GITHUB_TOKEN", "")
        headers: dict[str, str] = {"Accept": "application/vnd.github.v3.raw"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self._client = httpx.Client(headers=headers, timeout=30.0)

    def fetch_action_yaml(self, ref: ActionRef) -> str | None:
        """Fetch action.yml or action.yaml content for an action ref.

        Returns the raw YAML string, or None if not found.
        """
        base_path = ref.path if ref.path else ""
        for filename in ("action.yml", "action.yaml"):
            path = f"{base_path}/{filename}" if base_path else filename
            url = (
                f"https://api.github.com/repos/{ref.owner}/{ref.repo}"
                f"/contents/{path}?ref={ref.ref}"
            )
            resp = self._client.get(url)
            if resp.status_code == 200:
                return resp.text
        return None

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> GitHubClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
