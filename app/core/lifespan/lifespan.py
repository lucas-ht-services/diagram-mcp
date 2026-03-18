import logging
from contextlib import AsyncExitStack, asynccontextmanager
from typing import TYPE_CHECKING

from app.core.logging import setup_logging


if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from fastapi import FastAPI


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    setup_logging()

    async with AsyncExitStack():
        yield
