import logging
import sys

from colorama import init as colorama_init

from app.core.config import settings
from app.core.logging.format import Formatter


LOG_FORMAT = (
    "%(asctime)s %(levelname)s%(sep_at)s%(name)s%(sep_dot)s%(funcName)s%(sep_colon)s %(message)s"
)
DATE_FORMAT = "%H:%M:%S"


def setup_logging() -> None:
    """
    Initialize logging configuration.
    """
    colorama_init(autoreset=True, strip=False)
    log_level = settings.log_level.upper()

    root = logging.getLogger()

    for handler in list(root.handlers):
        root.removeHandler(handler)

    formatter = Formatter(LOG_FORMAT, DATE_FORMAT)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root.setLevel(logging.INFO)
    root.addHandler(handler)

    logging.getLogger("app").setLevel(log_level)

    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)

    logging.getLogger("celery").setLevel(logging.INFO)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
