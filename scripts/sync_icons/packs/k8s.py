import re
from typing import TYPE_CHECKING

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import clone_repo
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path


class K8sPackProcessor(PackProcessor):
    name = "k8s"

    def download(self) -> Path:
        return clone_repo(
            self.config["repo"],
            self.download_dir,
            sparse_paths=self.config.get("sparse_paths", []),
        )

    def discover(self, root: Path) -> list[Path]:
        svg_dir = root / "icons" / "svg"
        if not svg_dir.exists():
            return []
        return sorted(svg_dir.rglob("*.svg"))

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        by_slug: dict[str, list[Path]] = {}
        for p in candidates:
            slug = self.normalize_name(p)
            if slug:
                by_slug.setdefault(slug, []).append(p)

        selected: list[Path] = []
        for paths in by_slug.values():
            labeled = [p for p in paths if "labeled" in str(p).lower()]
            pool = labeled or paths
            selected.append(max(pool, key=lambda p: p.stat().st_size))
        return selected

    def normalize_name(self, path: Path) -> str:
        name = path.stem
        name = re.sub(r"[-_]\d{2,}$", "", name)
        return to_kebab_case(name)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        aliases = self._build_aliases(slug)
        return IconEntry(slug=slug, source_path=str(path), kind="k8s-resource", aliases=aliases)
