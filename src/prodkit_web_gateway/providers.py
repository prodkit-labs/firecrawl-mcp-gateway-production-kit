from __future__ import annotations

from dataclasses import dataclass

from .policy import PAGES, require_allowed_url


class ProviderError(Exception):
    """Raised when a provider adapter cannot serve a request."""


@dataclass(frozen=True)
class ProviderDecision:
    attempted_provider: str
    selected_provider: str
    status: str
    reason: str


class FixtureProvider:
    name = "local-fixture-provider"

    def crawl_url(self, url: str) -> dict[str, str]:
        page = require_allowed_url(url)
        return {"url": page.url, "title": page.title, "markdown": page.markdown}

    def search(self, query: str) -> list[dict[str, str]]:
        lowered = query.lower()
        return [
            {"url": page.url, "title": page.title}
            for page in PAGES.values()
            if (
                lowered in page.title.lower()
                or lowered in page.markdown.lower()
                or lowered in page.tags
            )
        ]

    def extract_page(self, url: str) -> dict[str, str]:
        page = require_allowed_url(url)
        return {"url": page.url, "title": page.title, "text": page.markdown.replace("# ", "")}


class FailingProvider:
    name = "failing-provider"

    def crawl_url(self, url: str) -> dict[str, str]:
        raise ProviderError("provider_unavailable")

    def search(self, query: str) -> list[dict[str, str]]:
        raise ProviderError("provider_unavailable")

    def extract_page(self, url: str) -> dict[str, str]:
        raise ProviderError("provider_unavailable")


def choose_provider(primary_failed: bool) -> ProviderDecision:
    if not primary_failed:
        return ProviderDecision(
            attempted_provider="local-fixture-provider",
            selected_provider="local-fixture-provider",
            status="primary_selected",
            reason="ok",
        )
    return ProviderDecision(
        attempted_provider="failing-provider",
        selected_provider="local-fixture-provider",
        status="fallback_selected",
        reason="provider_unavailable",
    )
