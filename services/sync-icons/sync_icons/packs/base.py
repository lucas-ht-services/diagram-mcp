from __future__ import annotations

import hashlib
import logging
import re
import shutil
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ..core.config import ASSETS_DIR
from ..models import IconEntry
from ..process.aliases import generate_aliases
from ..process.kinds import generate_kinds
from ..process.registry import write_pack_metadata
from ..process.svg import optimize_svgo, sanitize_svg, validate_svg


if TYPE_CHECKING:
    from ..core.logging.progress import ProgressBar


logger = logging.getLogger("sync_icons")


class PackProcessor(ABC):
    name: str  # e.g. "aws"

    def __init__(self, source_config: dict[str, Any], tmp_dir: Path) -> None:
        self.config = source_config
        self.tmp_dir = tmp_dir
        self.download_dir = tmp_dir / self.name

    @abstractmethod
    def download(self) -> Path:
        """
        Download source material into self.download_dir and return the root.
        """

    @abstractmethod
    def discover(self, root: Path) -> list[Path]:
        """
        Glob for candidate SVG files.
        """

    @abstractmethod
    def select_variant(self, candidates: list[Path]) -> list[Path]:
        """
        Pick the preferred file per logical icon.
        """

    @abstractmethod
    def normalize_name(self, path: Path) -> str:
        """
        Return a kebab-case slug for the icon.
        """

    def build_entry(self, path: Path) -> IconEntry:
        """
        Build an IconEntry from a selected SVG path. Override for aliases/kind.
        """
        return IconEntry(slug=self.normalize_name(path), source_path=str(path))

    def _build_aliases(self, slug: str, *, original_name: str | None = None) -> list[str]:
        """
        Build a standard alias list from a slug and optional original name.
        """
        aliases: list[str] = []
        slug_readable = slug.replace("-", " ")
        if original_name is not None:
            readable = re.sub(r"[-_]+", " ", original_name).strip().lower()
            if readable and readable != slug_readable:
                aliases.append(readable)

        if slug_readable != slug and slug_readable not in aliases:
            aliases.append(slug_readable)
        return aliases

    def run(self, *, pbar: ProgressBar | None = None) -> list[IconEntry]:
        """
        Execute the full pipeline and return the list of written icons.
        """
        root = self.download()
        candidates = self.discover(root)
        logger.debug("[%s] Discovered %d candidate SVGs", self.name, len(candidates))

        selected = self.select_variant(candidates)
        logger.debug("[%s] Selected %d icons", self.name, len(selected))

        if pbar is not None:
            pbar.add_total(len(selected))

        pack_dir = ASSETS_DIR / self.name
        pack_dir.mkdir(parents=True, exist_ok=True)

        written: list[IconEntry] = []
        seen_slugs: set[str] = set()
        svgo_available = shutil.which("svgo") is not None
        if not svgo_available:
            logger.warning("[%s] svgo not available, skipping optimization", self.name)

        for svg_path in selected:
            if pbar is not None:
                pbar.update()

            entry = self.build_entry(svg_path)
            if entry.slug in seen_slugs:
                continue
            seen_slugs.add(entry.slug)

            raw = Path(svg_path).read_bytes()
            clean = sanitize_svg(raw)
            if clean is None:
                logger.warning("[%s] Skipping malformed SVG: %s", self.name, svg_path)
                continue

            dest = pack_dir / f"{entry.slug}.svg"

            if dest.exists():
                existing_hash = hashlib.sha256(dest.read_bytes()).hexdigest()
                new_hash = hashlib.sha256(clean).hexdigest()
                if existing_hash == new_hash:
                    written.append(entry)
                    continue

            dest.write_bytes(clean)

            if not validate_svg(dest):
                dest.unlink(missing_ok=True)
                continue

            if svgo_available:
                optimize_svgo(dest)

            written.append(entry)

        current_slugs = {e.slug for e in written}
        for existing in pack_dir.glob("*.svg"):
            if existing.stem not in current_slugs:
                logger.info("[%s] Removing stale icon: %s", self.name, existing.name)
                existing.unlink()

        kinds_map = generate_kinds(written, self.name)
        for entry in written:
            if entry.slug in kinds_map:
                entry.kinds = kinds_map[entry.slug]

        aliases = generate_aliases(written, self.name)
        for entry in written:
            if entry.slug in aliases:
                existing = set(entry.aliases)
                for alias in aliases[entry.slug]:
                    if alias not in existing:
                        entry.aliases.append(alias)
                        existing.add(alias)

        write_pack_metadata(
            self.name,
            written,
            source=self.config.get("url", self.config.get("repo", "")),
            license_text=self.config.get("license", "Unknown"),
        )

        return written
