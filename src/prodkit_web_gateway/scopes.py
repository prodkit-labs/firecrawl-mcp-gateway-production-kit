from __future__ import annotations

from dataclasses import dataclass

from .auth import Subject


class ScopeError(Exception):
    """Raised when a subject lacks the required tool scope."""


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    required_scope: str
    estimated_cost_units: int
    description: str


TOOLS: dict[str, ToolDefinition] = {
    "crawl_url": ToolDefinition(
        name="crawl_url",
        required_scope="web:crawl",
        estimated_cost_units=3,
        description="Crawl one reviewed fixture URL.",
    ),
    "search_web_fixture": ToolDefinition(
        name="search_web_fixture",
        required_scope="web:search",
        estimated_cost_units=1,
        description="Search bundled web fixture metadata.",
    ),
    "extract_page": ToolDefinition(
        name="extract_page",
        required_scope="web:extract",
        estimated_cost_units=2,
        description="Extract title and text from one reviewed fixture URL.",
    ),
}


def list_tools() -> list[dict[str, str | int]]:
    return [
        {
            "name": tool.name,
            "required_scope": tool.required_scope,
            "estimated_cost_units": tool.estimated_cost_units,
            "description": tool.description,
        }
        for tool in TOOLS.values()
    ]


def require_scope(subject: Subject, tool_name: str) -> ToolDefinition:
    tool = TOOLS.get(tool_name)
    if tool is None:
        raise ScopeError("unknown_tool")
    if tool.required_scope not in subject.scopes:
        raise ScopeError("missing_scope")
    return tool
