from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Icon:
    id: str
    pack: str
    name: str
    kinds: tuple[str, ...]
    aliases: tuple[str, ...]
    path: str


@dataclass(frozen=True, slots=True)
class PackInfo:
    name: str
    source: str
    license: str
    icon_count: int
