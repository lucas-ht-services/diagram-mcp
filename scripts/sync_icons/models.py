from pydantic import BaseModel, Field


class IconEntry(BaseModel):
    slug: str
    source_path: str
    kinds: list[str] = Field(default_factory=list)
    aliases: list[str] = Field(default_factory=list)


class PackMetadata(BaseModel):
    pack: str
    source: str
    license: str
    synced_at: str
    icon_count: int
    icons: dict[str, dict]
