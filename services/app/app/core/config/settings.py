import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import Field
from pydantic_settings import BaseSettings


SERVICE_ROOT = Path(__file__).resolve().parents[3]
ASSETS_DIR = SERVICE_ROOT / "assets" / "icons"
SOURCES_TOML = SERVICE_ROOT / "icon-sources.toml"
ICON_KINDS_TOML = SERVICE_ROOT / "icon-kinds.toml"


class Settings(BaseSettings):
    debug: bool = Field(
        default=False,
        description="Enable debug mode",
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="DEBUG",
        description="Logging level",
    )
    auth_token: str | None = Field(
        default=None,
        description="Bearer token for MCP endpoint authentication. If unset, the endpoint is open.",
    )


@lru_cache(maxsize=1)
def load_sources() -> dict[str, Any]:
    return tomllib.loads(SOURCES_TOML.read_text())


@lru_cache(maxsize=1)
def load_icon_kinds() -> list[dict[str, str]]:
    data = tomllib.loads(ICON_KINDS_TOML.read_text())
    return data.get("kinds", [])


settings = Settings()
