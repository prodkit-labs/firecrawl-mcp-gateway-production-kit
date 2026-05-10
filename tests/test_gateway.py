from prodkit_web_gateway.audit import AuditRecorder
from prodkit_web_gateway.auth import issue_local_token
from prodkit_web_gateway.gateway import WebGateway
from prodkit_web_gateway.providers import FailingProvider
from prodkit_web_gateway.quotas import InMemoryQuotaStore
from prodkit_web_gateway.settings import Settings


def token(scopes: frozenset[str]) -> str:
    return issue_local_token(
        "developer",
        scopes,
        secret="test-secret",
        ttl_seconds=60,
    )


def gateway(limit: int = 5, failing: bool = False) -> WebGateway:
    return WebGateway(
        settings=Settings(demo_token="test-secret", token_ttl_seconds=60, quota_limit=limit),
        quota_store=InMemoryQuotaStore(limit=limit),
        audit=AuditRecorder(),
        provider=FailingProvider() if failing else None,
    )


def test_gateway_crawls_allowed_url() -> None:
    web_gateway = gateway()

    result = web_gateway.call_tool(
        "crawl_url",
        {"url": "https://example.com/docs/gateway-safety"},
        token(frozenset({"web:crawl"})),
    )

    assert result["ok"] is True
    assert result["result"]["title"] == "Gateway Safety Fixture"
    assert result["estimated_cost_units"] == 3
    assert web_gateway.audit.events[-1].outcome == "allowed"


def test_gateway_lists_tool_metadata() -> None:
    tools = gateway().list_tools()

    assert {tool["name"] for tool in tools} == {
        "crawl_url",
        "search_web_fixture",
        "extract_page",
    }
    assert all(tool["estimated_cost_units"] for tool in tools)


def test_gateway_denies_missing_scope() -> None:
    result = gateway().call_tool(
        "crawl_url",
        {"url": "https://example.com/docs/gateway-safety"},
        token(frozenset({"web:search"})),
    )

    assert result == {"ok": False, "error": "missing_scope"}


def test_gateway_denies_unreviewed_url() -> None:
    web_gateway = gateway()

    result = web_gateway.call_tool(
        "crawl_url",
        {"url": "https://unreviewed.example/private"},
        token(frozenset({"web:crawl"})),
    )

    assert result == {"ok": False, "error": "url_not_allowed"}
    assert web_gateway.audit.events[-1].boundary_result == "denied"


def test_gateway_denies_quota_exhaustion() -> None:
    web_gateway = gateway(limit=1)
    local_token = token(frozenset({"web:search"}))

    assert web_gateway.call_tool("search_web_fixture", {"query": "gateway"}, local_token)["ok"]
    result = web_gateway.call_tool("search_web_fixture", {"query": "gateway"}, local_token)

    assert result == {"ok": False, "error": "quota_exceeded"}


def test_gateway_falls_back_to_fixture_provider() -> None:
    web_gateway = gateway(failing=True)

    result = web_gateway.call_tool(
        "extract_page",
        {"url": "https://example.com/docs/provider-fallback"},
        token(frozenset({"web:extract"})),
    )

    assert result["ok"] is True
    assert result["provider"] == "local-fixture-provider"
    assert web_gateway.audit.events[-1].provider_result == "fallback_selected"
