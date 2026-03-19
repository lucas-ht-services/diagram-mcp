import json
import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from ..core.config import ASSETS_DIR
from ..models import IconEntry, PackMetadata


if TYPE_CHECKING:
    from pathlib import Path


logger = logging.getLogger("sync_icons")


def write_pack_metadata(
    pack: str,
    icons: list[IconEntry],
    *,
    source: str,
    license_text: str,
) -> PackMetadata:
    pack_dir = ASSETS_DIR / pack
    pack_dir.mkdir(parents=True, exist_ok=True)

    icons_dict: dict[str, dict] = {}
    for icon in sorted(icons, key=lambda i: i.slug):
        icons_dict[icon.slug] = {
            "path": f"icons/{pack}/{icon.slug}.svg",
            "kinds": icon.kinds,
            "aliases": icon.aliases,
        }

    meta = PackMetadata(
        pack=pack,
        source=source,
        license=license_text,
        synced_at=datetime.now(UTC).isoformat(),
        icon_count=len(icons),
        icons=icons_dict,
    )

    meta_path = pack_dir / "icons.json"
    meta_path.write_text(json.dumps(meta.model_dump(), indent=2) + "\n")

    logger.info("[%s] Wrote metadata for %d icons", pack, len(icons))
    return meta


def write_global_index(packs: list[str]) -> Path:
    index = {pack: f"icons/{pack}/icons.json" for pack in sorted(packs)}

    out = ASSETS_DIR / "icons.json"
    out.write_text(json.dumps(index, indent=2) + "\n")

    logger.info("Wrote global index for %d packs", len(packs))
    return out
