import json
import logging
from typing import TYPE_CHECKING, Any

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import clone_repo
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path


logger = logging.getLogger("sync_icons")


class LucidePackProcessor(PackProcessor):
    name = "lucide"

    def __init__(self, source_config: dict[str, Any], tmp_dir: Path) -> None:
        super().__init__(source_config, tmp_dir)
        self._icon_meta: dict[str, dict] = {}

    def download(self) -> Path:
        root = clone_repo(self.config["repo"], self.download_dir)
        self._load_metadata(root)
        return root

    def discover(self, root: Path) -> list[Path]:
        return sorted((root / "icons").glob("*.svg"))

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        # One file per icon
        return candidates

    def normalize_name(self, path: Path) -> str:
        return to_kebab_case(path.stem)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        meta = self._icon_meta.get(slug, {})
        aliases = list(meta.get("tags", []))
        categories = meta.get("categories", [])
        aliases.extend(categories)
        return IconEntry(slug=slug, source_path=str(path), kind="ui", aliases=aliases)

    def _load_metadata(self, root: Path) -> None:
        icons_dir = root / "icons"
        if not icons_dir.exists():
            return
        for json_path in icons_dir.glob("*.json"):
            slug = to_kebab_case(json_path.stem)
            try:
                data = json.loads(json_path.read_text())
                self._icon_meta[slug] = data
            except json.JSONDecodeError, OSError:
                logger.warning("[lucide] Failed to read metadata: %s", json_path.name)
