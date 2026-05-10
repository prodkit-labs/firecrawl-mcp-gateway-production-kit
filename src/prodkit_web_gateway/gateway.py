from __future__ import annotations

from typing import Any

from .audit import AuditRecorder
from .auth import AuthError, authenticate_local_token
from .policy import BoundaryError
from .providers import FailingProvider, FixtureProvider, ProviderError, choose_provider
from .quotas import InMemoryQuotaStore, QuotaError
from .scopes import ScopeError, list_tools, require_scope
from .settings import Settings, get_settings


class WebGateway:
    def __init__(
        self,
        *,
        settings: Settings | None = None,
        quota_store: InMemoryQuotaStore | None = None,
        audit: AuditRecorder | None = None,
        provider: FixtureProvider | FailingProvider | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.quota_store = quota_store or InMemoryQuotaStore(limit=self.settings.quota_limit)
        self.audit = audit or AuditRecorder()
        self.provider = provider or FixtureProvider()
        self.fallback_provider = FixtureProvider()

    def list_tools(self) -> list[dict[str, str | int]]:
        return list_tools()

    def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        token: str | None,
    ) -> dict[str, Any]:
        target = str(arguments.get("url") or arguments.get("query") or "")
        subject_id: str | None = None
        try:
            subject = authenticate_local_token(token, secret=self.settings.demo_token)
            subject_id = subject.subject_id
        except AuthError as exc:
            self.audit.record(
                subject_id=None,
                tool_name=tool_name,
                target=target,
                auth_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            tool = require_scope(subject, tool_name)
        except ScopeError as exc:
            self.audit.record(
                subject_id=subject_id,
                tool_name=tool_name,
                target=target,
                auth_result="allowed",
                scope_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            remaining = self.quota_store.check_and_consume(
                subject.subject_id,
                tool_name,
                tool.estimated_cost_units,
            )
        except QuotaError as exc:
            self.audit.record(
                subject_id=subject_id,
                tool_name=tool_name,
                target=target,
                auth_result="allowed",
                scope_result="allowed",
                quota_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        provider_used = self.provider.name
        try:
            result = self._execute(tool_name, arguments, self.provider)
            provider_decision = choose_provider(primary_failed=False)
        except ProviderError:
            provider_decision = choose_provider(primary_failed=True)
            provider_used = self.fallback_provider.name
            try:
                result = self._execute(tool_name, arguments, self.fallback_provider)
            except BoundaryError as exc:
                return self._deny_boundary(subject_id, tool_name, target, provider_used, str(exc))
        except BoundaryError as exc:
            return self._deny_boundary(subject_id, tool_name, target, provider_used, str(exc))

        self.audit.record(
            subject_id=subject_id,
            tool_name=tool_name,
            target=target,
            provider=provider_used,
            auth_result="allowed",
            scope_result="allowed",
            quota_result="allowed",
            boundary_result="allowed",
            provider_result=provider_decision.status,
            outcome="allowed",
            reason=provider_decision.reason,
            metadata={
                "estimated_cost_units": str(tool.estimated_cost_units),
                "remaining_quota": str(remaining),
                "spent_units": str(self.quota_store.spent_units(subject.subject_id)),
                "selected_provider": provider_decision.selected_provider,
            },
        )
        return {
            "ok": True,
            "result": result,
            "remaining_quota": remaining,
            "estimated_cost_units": tool.estimated_cost_units,
            "provider": provider_decision.selected_provider,
        }

    def _deny_boundary(
        self,
        subject_id: str | None,
        tool_name: str,
        target: str,
        provider: str,
        reason: str,
    ) -> dict[str, Any]:
        self.audit.record(
            subject_id=subject_id,
            tool_name=tool_name,
            target=target,
            provider=provider,
            auth_result="allowed",
            scope_result="allowed",
            quota_result="allowed",
            boundary_result="denied",
            provider_result="not_called",
            outcome="denied",
            reason=reason,
        )
        return {"ok": False, "error": reason}

    def _execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        provider: FixtureProvider | FailingProvider,
    ) -> dict[str, Any] | list[dict[str, str]]:
        if tool_name == "crawl_url":
            return provider.crawl_url(str(arguments.get("url", "")))
        if tool_name == "search_web_fixture":
            return {"results": provider.search(str(arguments.get("query", "")))}
        if tool_name == "extract_page":
            return provider.extract_page(str(arguments.get("url", "")))
        raise ScopeError("unknown_tool")
