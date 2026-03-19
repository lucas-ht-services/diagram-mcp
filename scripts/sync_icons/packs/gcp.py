from typing import TYPE_CHECKING

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import clone_repo
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path


class GcpPackProcessor(PackProcessor):
    name = "gcp"

    def download(self) -> Path:
        return clone_repo(self.config["repo"], self.download_dir)

    def discover(self, root: Path) -> list[Path]:
        return sorted(root.rglob("*.svg"))

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        seen: dict[str, Path] = {}
        for p in candidates:
            slug = self.normalize_name(p)
            if not slug:
                continue
            name_lower = p.stem.lower()
            if "card" in name_lower and slug in seen:
                continue
            seen[slug] = p
        return list(seen.values())

    def normalize_name(self, path: Path) -> str:
        return to_kebab_case(path.stem)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        aliases = self._build_aliases(slug, original_name=path.stem)
        return IconEntry(slug=slug, source_path=str(path), kind="cloud-service", aliases=aliases)
