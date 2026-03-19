import re
from typing import TYPE_CHECKING

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import clone_repo
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path


class CncfPackProcessor(PackProcessor):
    name = "cncf"

    def download(self) -> Path:
        return clone_repo(
            self.config["repo"],
            self.download_dir,
            sparse_paths=self.config.get("sparse_paths", []),
        )

    def discover(self, root: Path) -> list[Path]:
        candidates = sorted(root.rglob("*.svg"))
        return [p for p in candidates if "/icon/color/" in str(p) or "\\icon\\color\\" in str(p)]

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        by_project: dict[str, list[Path]] = {}
        for p in candidates:
            project = self._extract_project(p)
            if project:
                by_project.setdefault(project, []).append(p)

        selected: list[Path] = []
        for paths in by_project.values():
            icon_color = [p for p in paths if p.stem.endswith("-icon-color")]
            if icon_color:
                selected.append(icon_color[0])
            else:
                selected.append(paths[0])
        return selected

    def normalize_name(self, path: Path) -> str:
        project = self._extract_project(path) or path.stem
        return to_kebab_case(project)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        project = self._extract_project(path)
        aliases = self._build_aliases(slug, original_name=project)
        return IconEntry(slug=slug, source_path=str(path), kind="cncf-project", aliases=aliases)

    @staticmethod
    def _extract_project(path: Path) -> str | None:
        match = re.search(r"projects/([^/]+)/", str(path))
        return match.group(1) if match else None
