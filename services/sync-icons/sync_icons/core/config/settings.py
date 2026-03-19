import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, CliSuppress, SettingsConfigDict


SERVICE_ROOT = Path(__file__).resolve().parents[3]
ASSETS_DIR = SERVICE_ROOT / "assets" / "icons"
SOURCES_TOML = SERVICE_ROOT / "icon-sources.toml"
ICON_KINDS_TOML = SERVICE_ROOT / "icon-kinds.toml"

MAX_SVG_SIZE = 200 * 1024  # 200 KB


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=SERVICE_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        cli_parse_args=True,
        cli_kebab_case=True,
        cli_implicit_flags=True,
    )

    packs: str | None = Field(
        default=None,
        description="Comma-separated list of packs to sync (default: all)",
    )
    clean: bool = Field(
        default=False,
        description="Remove existing assets before syncing",
    )
    verbose: bool = Field(
        default=False,
        description="Enable debug logging",
    )
    aliases: bool = Field(
        default=True,
        description="Enable LLM-based alias generation",
    )
    kinds: bool = Field(
        default=True,
        description="Enable LLM-based kind generation",
    )
    openai_api_key: CliSuppress[SecretStr | None] = None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


@lru_cache(maxsize=1)
def load_sources() -> dict[str, Any]:
    return tomllib.loads(SOURCES_TOML.read_text())


@lru_cache(maxsize=1)
def load_icon_kinds() -> list[dict[str, str]]:
    data = tomllib.loads(ICON_KINDS_TOML.read_text())
    return data.get("kinds", [])
