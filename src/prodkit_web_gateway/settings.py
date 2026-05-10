from __future__ import annotations

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    demo_token: str = "local-demo-token"
    token_ttl_seconds: int = 3600
    quota_limit: int = 5


def get_settings() -> Settings:
    return Settings(
        demo_token=getenv("WEB_GATEWAY_TOKEN", "local-demo-token"),
        token_ttl_seconds=int(getenv("WEB_GATEWAY_TOKEN_TTL_SECONDS", "3600")),
        quota_limit=int(getenv("WEB_GATEWAY_QUOTA_LIMIT", "5")),
    )
