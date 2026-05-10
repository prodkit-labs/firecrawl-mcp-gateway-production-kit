from __future__ import annotations

from dataclasses import dataclass


class BoundaryError(Exception):
    """Raised when a request is outside the local URL policy."""


@dataclass(frozen=True)
class PageFixture:
    url: str
    title: str
    markdown: str
    tags: frozenset[str]


PAGES: dict[str, PageFixture] = {
    "https://example.com/docs/gateway-safety": PageFixture(
        url="https://example.com/docs/gateway-safety",
        title="Gateway Safety Fixture",
        markdown="# Gateway Safety\nUse allow-lists, quotas, and audit events.",
        tags=frozenset({"gateway", "safety", "mcp"}),
    ),
    "https://example.com/docs/provider-fallback": PageFixture(
        url="https://example.com/docs/provider-fallback",
        title="Provider Fallback Fixture",
        markdown="# Provider Fallback\nRecord provider errors before selecting fallback.",
        tags=frozenset({"provider", "fallback", "ops"}),
    ),
}


def require_allowed_url(url: str) -> PageFixture:
    try:
        return PAGES[url]
    except KeyError as exc:
        raise BoundaryError("url_not_allowed") from exc
