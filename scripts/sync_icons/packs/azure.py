import re
from typing import TYPE_CHECKING

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import download_zip
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path


class AzurePackProcessor(PackProcessor):
    name = "azure"

    def download(self) -> Path:
        return download_zip(self.config["url"], self.download_dir)

    def discover(self, root: Path) -> list[Path]:
        return sorted(root.rglob("*.svg"))

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        seen: dict[str, Path] = {}
        for p in candidates:
            slug = self.normalize_name(p)
            if slug and slug not in seen:
                seen[slug] = p
        return list(seen.values())

    def normalize_name(self, path: Path) -> str:
        name = path.stem
        name = re.sub(r"^\d+-icon-service-", "", name)
        name = re.sub(r"^\d+-", "", name)
        return to_kebab_case(name)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        original = re.sub(r"^\d+-icon-service-", "", path.stem)
        original = re.sub(r"^\d+-", "", original)
        aliases = self._build_aliases(slug, original_name=original)
        return IconEntry(slug=slug, source_path=str(path), kind="cloud-service", aliases=aliases)
