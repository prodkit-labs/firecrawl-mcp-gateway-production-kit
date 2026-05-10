from __future__ import annotations

import json

from prodkit_web_gateway.auth import issue_local_token
from prodkit_web_gateway.gateway import WebGateway
from prodkit_web_gateway.settings import get_settings


def main() -> None:
    settings = get_settings()
    token = issue_local_token(
        "local-developer",
        frozenset({"web:crawl", "web:search", "web:extract"}),
        secret=settings.demo_token,
        ttl_seconds=settings.token_ttl_seconds,
    )
    gateway = WebGateway(settings=settings)
    calls = [
        ("crawl_url", {"url": "https://example.com/docs/gateway-safety"}),
        ("search_web_fixture", {"query": "fallback"}),
        ("extract_page", {"url": "https://example.com/docs/provider-fallback"}),
    ]
    for tool_name, arguments in calls:
        result = gateway.call_tool(tool_name, arguments, token)
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
