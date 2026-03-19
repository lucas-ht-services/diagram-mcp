import json
import logging
from difflib import SequenceMatcher
from pathlib import Path

from app.core.icons.models import Icon, PackInfo


logger = logging.getLogger(__name__)

ASSETS_DIR = Path(__file__).resolve().parents[3] / "assets"


class IconRegistry:
    """
    In-memory icon registry with fuzzy search.
    """

    def __init__(self, assets_dir: Path = ASSETS_DIR) -> None:
        self._icons: dict[str, Icon] = {}
        self._packs: dict[str, PackInfo] = {}
        self._search_corpus: list[tuple[str, str]] = []
        self.__load(assets_dir)

    def __load(self, assets_dir: Path) -> None:
        index_path = assets_dir / "icons" / "icons.json"
        index: dict[str, str] = json.loads(index_path.read_text())

        for pack_name, rel_path in index.items():
            pack_path = assets_dir / rel_path
            data = json.loads(pack_path.read_text())

            self._packs[pack_name] = PackInfo(
                name=pack_name,
                source=data.get("source", ""),
                license=data.get("license", ""),
                icon_count=data.get("icon_count", 0),
            )

            icons: dict[str, dict[str, object]] = data.get("icons", {})
            for icon_id, entry in icons.items():
                full_id = f"{pack_name}/{icon_id}"
                aliases = tuple(entry.get("aliases", ()))
                kinds = tuple(entry.get("kinds", ()))

                icon = Icon(
                    id=full_id,
                    pack=pack_name,
                    name=icon_id,
                    kinds=kinds,
                    aliases=aliases,
                    path=str(entry.get("path", "")),
                )
                self._icons[full_id] = icon

                self._search_corpus.append((icon_id.lower(), full_id))
                self._search_corpus.append((full_id.lower(), full_id))
                for k in kinds:
                    self._search_corpus.append((k.lower(), full_id))
                for alias in aliases:
                    self._search_corpus.append((alias.lower(), full_id))

        logger.info(
            "Loaded icon registry: %d icons across %d packs",
            len(self._icons),
            len(self._packs),
        )

    def get(self, icon_id: str) -> Icon | None:
        """
        Get an icon by its full ID (e.g. 'aws/ec2').
        """
        return self._icons.get(icon_id)

    def list_packs(self) -> list[PackInfo]:
        """
        List all available icon packs.
        """
        return sorted(self._packs.values(), key=lambda p: p.name)

    def list_icons(self, pack: str | None = None, kind: str | None = None) -> list[Icon]:
        """
        List icons, optionally filtered by pack and/or kind.
        """
        icons = self._icons.values()
        if pack:
            icons = [i for i in icons if i.pack == pack]
        if kind:
            kind_lower = kind.lower()
            icons = [i for i in icons if kind_lower in (k.lower() for k in i.kinds)]
        return sorted(icons, key=lambda i: i.id)

    def search(self, query: str, pack: str | None = None, limit: int = 25) -> list[Icon]:
        """
        Fuzzy-search icons by name, alias, or kind.
        """
        query_lower = query.lower().strip()
        if not query_lower:
            return []

        scored: dict[str, float] = {}
        pack_prefix = f"{pack}/" if pack else None

        for term, icon_id in self._search_corpus:
            if pack_prefix and not icon_id.startswith(pack_prefix):
                continue

            score = self.__score(query_lower, term)
            if score > 0.4 and (icon_id not in scored or score > scored[icon_id]):
                scored[icon_id] = score

        ranked = sorted(scored, key=scored.__getitem__, reverse=True)[:limit]
        return [self._icons[icon_id] for icon_id in ranked]

    @staticmethod
    def __score(query: str, term: str) -> float:
        if query == term:
            return 1.0
        if term.startswith(query):
            return 0.9
        if query in term:
            return 0.8
        if term in query:
            return 0.75
        ratio = SequenceMatcher(None, query, term).ratio()
        return ratio if ratio > 0.5 else 0.0
