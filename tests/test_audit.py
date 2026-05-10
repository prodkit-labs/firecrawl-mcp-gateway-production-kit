import json

from prodkit_web_gateway.audit import AuditRecorder


def test_audit_jsonl_contains_required_fields(tmp_path) -> None:
    recorder = AuditRecorder()
    recorder.record(
        subject_id="developer",
        tool_name="crawl_url",
        target="https://example.com/docs/gateway-safety",
        provider="local-fixture-provider",
        auth_result="allowed",
        scope_result="allowed",
        quota_result="allowed",
        boundary_result="allowed",
        provider_result="primary_selected",
        outcome="allowed",
        reason="ok",
    )
    output = tmp_path / "audit.jsonl"
    recorder.write_jsonl(output)

    event = json.loads(output.read_text(encoding="utf-8"))

    assert event["request_id"]
    assert event["tool_name"] == "crawl_url"
    assert event["provider"] == "local-fixture-provider"
