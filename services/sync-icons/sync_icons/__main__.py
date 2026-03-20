import logging
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .core.config import ASSETS_DIR, get_settings, load_sources
from .core.logging import setup_logging
from .core.logging.progress import ProgressBar
from .packs import ALL_PROCESSORS
from .process.registry import write_global_index


logger = logging.getLogger("sync_icons")


def _process_pack(
    pack_name: str,
    sources: dict,
    pbar: ProgressBar,
) -> tuple[str, list | None]:
    processor_cls = ALL_PROCESSORS[pack_name]
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"sync_icons_{pack_name}_"))

    try:
        if pack_name not in sources:
            logger.error("No source config for pack '%s' in sources.toml", pack_name)
            return pack_name, None

        processor = processor_cls(sources[pack_name], tmp_dir)
        icons = processor.run(pbar=pbar)
        logger.info("[%s] Synced %d icons", pack_name, len(icons))
        return pack_name, icons
    except Exception:
        logger.exception("Failed to sync pack '%s'", pack_name)
        return pack_name, None
    finally:
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> None:
    settings = get_settings()
    setup_logging(logging.DEBUG if settings.verbose else logging.INFO)

    icons_index = ASSETS_DIR / "icons.json"
    if not settings.clean and icons_index.exists():
        logger.info("Icons already synced, skipping (use --clean to force)")
        return

    if settings.clean and ASSETS_DIR.exists():
        logger.info("Cleaning assets directories")
        shutil.rmtree(ASSETS_DIR)

    pack_names = list(ALL_PROCESSORS)
    if settings.packs:
        pack_names = [p.strip() for p in settings.packs.split(",")]
        invalid = set(pack_names) - set(ALL_PROCESSORS)
        if invalid:
            logger.error("Unknown packs: %s (available: %s)", invalid, list(ALL_PROCESSORS))
            sys.exit(1)
    logging.info("Starting sync for packs: %s", pack_names)

    sources = load_sources()

    all_icons: dict[str, list] = {}
    failed: list[str] = []

    pbar = ProgressBar()

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(_process_pack, name, sources, pbar): name for name in pack_names}
        for future in as_completed(futures):
            pack_name, icons = future.result()
            if icons is not None:
                all_icons[pack_name] = icons
            else:
                failed.append(pack_name)

    if settings.packs:
        for pack_dir in ASSETS_DIR.iterdir():
            if (
                pack_dir.is_dir()
                and pack_dir.name not in all_icons
                and (pack_dir / "icons.json").exists()
            ):
                all_icons[pack_dir.name] = []

    if all_icons:
        write_global_index(list(all_icons))

    total = sum(len(icons) for icons in all_icons.values())
    logger.info("Sync complete: %d icons across %d packs", total, len(all_icons))
    if failed:
        logger.warning("Failed packs: %s", failed)
        sys.exit(1)


if __name__ == "__main__":
    main()
