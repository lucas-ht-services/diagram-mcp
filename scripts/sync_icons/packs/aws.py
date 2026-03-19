import re
from typing import TYPE_CHECKING

from ..core.utils import to_kebab_case
from ..models import IconEntry
from ..process.downloader import download_zip
from .base import PackProcessor


if TYPE_CHECKING:
    from pathlib import Path

_CATEGORY_MAP: dict[str, str] = {
    "compute": "compute",
    "storage": "storage",
    "databases": "database",
    "networking-content-delivery": "networking",
    "security-identity": "security",
    "analytics": "analytics",
    "application-integration": "integration",
    "management-tools": "management",
    "developer-tools": "developer-tools",
    "containers": "containers",
    "artificial-intelligence": "ai-ml",
    "end-user-computing": "end-user-computing",
    "business-applications": "business",
    "internet-of-things": "iot",
    "media-services": "media",
    "migration-modernization": "migration",
    "front-end-web-mobile": "frontend",
    "games": "games",
    "satellite": "satellite",
    "quantum-technologies": "quantum",
    "blockchain": "blockchain",
    "cloud-financial-management": "cost-management",
    "customer-enablement": "customer-enablement",
    "general-icons": "general",
    "customer-experience": "customer-experience",
    "multicloud-and-hybrid": "hybrid",
}


class AwsPackProcessor(PackProcessor):
    name = "aws"

    def download(self) -> Path:
        return download_zip(self.config["url"], self.download_dir)

    def discover(self, root: Path) -> list[Path]:
        return sorted(
            p
            for p in root.rglob("*.svg")
            if "__MACOSX" not in str(p) and "_Dark" not in p.stem and "_Light" not in p.stem
        )

    def select_variant(self, candidates: list[Path]) -> list[Path]:
        arch: dict[str, dict[int, Path]] = {}
        res: dict[str, dict[int, Path]] = {}
        group: dict[str, Path] = {}
        category: dict[str, dict[int, Path]] = {}

        for p in candidates:
            stem = p.stem
            slug = self.normalize_name(p)
            if not slug:
                continue

            if stem.startswith("Arch-Category_"):
                size = _extract_size(stem)
                category.setdefault(slug, {})[size] = p
            elif stem.startswith("Arch_"):
                size = _extract_size(stem)
                arch.setdefault(slug, {})[size] = p
            elif stem.startswith("Res_"):
                size = _extract_size(stem)
                res.setdefault(slug, {})[size] = p
            else:
                group[slug] = p

        selected: dict[str, Path] = {}
        selected.update(group)

        for slug, sizes in category.items():
            selected[slug] = _pick_best_size(sizes)

        for slug, sizes in res.items():
            selected[slug] = _pick_best_size(sizes)

        for slug, sizes in arch.items():
            selected[slug] = _pick_best_size(sizes)

        return list(selected.values())

    def normalize_name(self, path: Path) -> str:
        name = path.stem
        name = re.sub(r"^(Arch-Category_|Arch_|Res_)", "", name)
        name = re.sub(r"_(16|32|48|64)(_Dark|_Light)?$", "", name)
        name = re.sub(r"^(Amazon|AWS)[_-]", "", name)
        return to_kebab_case(name)

    def build_entry(self, path: Path) -> IconEntry:
        slug = self.normalize_name(path)
        kind = self._extract_kind(path)
        full_name = self._extract_full_name(path.stem)
        aliases = self._build_aliases(slug, original_name=full_name)
        return IconEntry(slug=slug, source_path=str(path), kind=kind, aliases=aliases)

    def _extract_full_name(self, stem: str) -> str | None:
        name = re.sub(r"^(Arch-Category_|Arch_|Res_)", "", stem)
        name = re.sub(r"_(16|32|48|64)$", "", name)
        if not name:
            return None

        return re.sub(r"[-_]+", " ", name).strip()

    def _extract_kind(self, path: Path) -> str:
        path_str = str(path)

        if "Architecture-Group" in path_str:
            return "group"
        if "Category-Icons" in path_str:
            return "category"
        if path.stem.startswith("Res_"):
            match = re.search(r"Res_([^/]+)/", path_str)
            if match:
                cat_slug = to_kebab_case(match.group(1))
                return _CATEGORY_MAP.get(cat_slug, "cloud-resource")
            return "cloud-resource"

        match = re.search(r"Arch_([^/]+)/", path_str)
        if match:
            cat_slug = to_kebab_case(match.group(1))
            return _CATEGORY_MAP.get(cat_slug, "cloud-service")
        return "cloud-service"


def _extract_size(stem: str) -> int:
    match = re.search(r"_(16|32|48|64)$", stem)
    return int(match.group(1)) if match else 0


def _pick_best_size(sizes: dict[int, Path]) -> Path:
    for size in (64, 48, 32, 16):
        if size in sizes:
            return sizes[size]
    return next(iter(sizes.values()))
