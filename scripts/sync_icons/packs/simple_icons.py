import json
import logging
import re
from typing import TYPE_CHECKING, Any

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import clone_repo
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path


logger = logging.getLogger("sync_icons")


class SimpleIconsPackProcessor(PackProcessor):
    name = "simple_icons"

    def __init__(self, source_config: dict[str, Any], tmp_dir: Path) -> None:
        super().__init__(source_config, tmp_dir)
        self._metadata: dict[str, dict] = {}

    def download(self) -> Path:
        root = clone_repo(self.config["repo"], self.download_dir)
        self._load_metadata(root)
        return root

    def discover(self, root: Path) -> list[Path]:
        return sorted((root / "icons").glob("*.svg"))

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        # One file per icon, no variants to select
        return candidates

    def normalize_name(self, path: Path) -> str:
        return to_kebab_case(path.stem)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        meta = self._metadata.get(path.stem, {})
        aliases: list[str] = []

        title = meta.get("title", "")
        if title:
            title_lower = title.lower()
            if title_lower != slug.replace("-", " ") and title_lower != slug:
                aliases.append(title_lower)

        aliases.extend(alt.lower() for alt in meta.get("aliases", {}).get("aka", []))

        aliases.extend(a for a in self._build_aliases(slug) if a not in aliases)

        return IconEntry(slug=slug, source_path=str(path), kind="brand", aliases=aliases)

    def _load_metadata(self, root: Path) -> None:
        meta_path = root / "data" / "simple-icons.json"
        if not meta_path.exists():
            logger.warning("[simple_icons] Metadata file not found: %s", meta_path)
            return
        data = json.loads(meta_path.read_text())
        icons_list = data if isinstance(data, list) else data.get("icons", [])
        for entry in icons_list:
            title = entry.get("title", "")
            file_slug = _title_to_si_slug(title)
            self._metadata[file_slug] = entry


def _title_to_si_slug(title: str) -> str:
    import unicodedata

    s = title
    for old, new in (("+", "plus"), (".", "dot"), ("&", "and"), ("\u00df", "ss")):
        s = s.replace(old, new)

    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")

    s = re.sub(r"[^a-zA-Z0-9]", "", s)
    return s.lower()
