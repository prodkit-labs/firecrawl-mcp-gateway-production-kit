from fastapi.testclient import TestClient

from prodkit_web_gateway.app import create_app


def test_fastapi_tool_path() -> None:
    client = TestClient(create_app())

    assert client.get("/healthz").json() == {"status": "ok"}
    tools = client.get("/tools").json()["tools"]
    assert tools[0]["name"] == "crawl_url"
    assert tools[0]["estimated_cost_units"] == 3

    token = client.post(
        "/demo/token",
        json={"subject_id": "developer", "scopes": ["web:crawl"]},
    ).json()["access_token"]

    response = client.post(
        "/tools/crawl_url",
        headers={"authorization": f"Bearer {token}"},
        json={"arguments": {"url": "https://example.com/docs/gateway-safety"}},
    )

    assert response.status_code == 200
    assert response.json()["result"]["title"] == "Gateway Safety Fixture"


def test_fastapi_scope_denial_path() -> None:
    client = TestClient(create_app())
    token = client.post(
        "/demo/token",
        json={"subject_id": "developer", "scopes": ["web:search"]},
    ).json()["access_token"]

    response = client.post(
        "/tools/crawl_url",
        headers={"authorization": f"Bearer {token}"},
        json={"arguments": {"url": "https://example.com/docs/gateway-safety"}},
    )

    assert response.status_code == 200
    assert response.json() == {"ok": False, "error": "missing_scope"}
