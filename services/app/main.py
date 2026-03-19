import logging
import sys

import uvicorn

from app.core.config import ASSETS_DIR, settings
from app.core.logging import setup_logging


logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()

    icons_index = ASSETS_DIR / "icons.json"
    if not icons_index.exists():
        logging.error(f"Icons index not found at {icons_index}. Run the sync_icons script first.")
        sys.exit(1)

    uvicorn.run(
        "app.app:fastapi_app",
        host="0.0.0.0",
        port=8000,
        workers=4,
        reload=settings.debug,
        log_config=None,
    )


if __name__ == "__main__":
    main()
