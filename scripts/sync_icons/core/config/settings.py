import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, CliSuppress, SettingsConfigDict


REPO_ROOT = Path(__file__).resolve().parents[4]
ASSETS_DIR = REPO_ROOT / "assets" / "icons"
SOURCES_TOML = Path(__file__).resolve().parent / "sources.toml"

MAX_SVG_SIZE = 200 * 1024  # 200 KB


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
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
    openai_api_key: CliSuppress[SecretStr | None] = None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def load_sources() -> dict[str, Any]:
    return tomllib.loads(SOURCES_TOML.read_text())
