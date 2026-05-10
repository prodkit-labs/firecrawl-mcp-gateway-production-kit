from __future__ import annotations

from pathlib import Path

from prodkit_web_gateway.auth import issue_local_token
from prodkit_web_gateway.gateway import WebGateway
from prodkit_web_gateway.settings import get_settings


def main() -> None:
    settings = get_settings()
    gateway = WebGateway(settings=settings)
    crawl_token = issue_local_token(
        "local-developer",
        frozenset({"web:crawl"}),
        secret=settings.demo_token,
        ttl_seconds=settings.token_ttl_seconds,
    )
    search_token = issue_local_token(
        "search-only",
        frozenset({"web:search"}),
        secret=settings.demo_token,
        ttl_seconds=settings.token_ttl_seconds,
    )
    gateway.call_tool("crawl_url", {"url": "https://example.com/docs/gateway-safety"}, crawl_token)
    gateway.call_tool("crawl_url", {"url": "https://example.com/docs/gateway-safety"}, search_token)
    gateway.call_tool("crawl_url", {"url": "https://unreviewed.example/private"}, crawl_token)
    gateway.call_tool("crawl_url", {"url": "https://example.com/docs/gateway-safety"}, None)
    gateway.audit.write_jsonl(Path("examples/fixtures/audit-events.jsonl"))


if __name__ == "__main__":
    main()
