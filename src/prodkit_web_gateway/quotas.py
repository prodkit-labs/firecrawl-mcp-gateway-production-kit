from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field


class QuotaError(Exception):
    """Raised when local quota is exhausted."""


@dataclass
class InMemoryQuotaStore:
    limit: int
    usage: dict[tuple[str, str], int] = field(default_factory=lambda: defaultdict(int))
    budget_units: dict[str, int] = field(default_factory=lambda: defaultdict(int))

    def check_and_consume(self, subject_id: str, tool_name: str, cost_units: int) -> int:
        key = (subject_id, tool_name)
        used = self.usage[key]
        if used >= self.limit:
            raise QuotaError("quota_exceeded")
        self.usage[key] = used + 1
        self.budget_units[subject_id] += cost_units
        return self.limit - self.usage[key]

    def spent_units(self, subject_id: str) -> int:
        return self.budget_units[subject_id]
