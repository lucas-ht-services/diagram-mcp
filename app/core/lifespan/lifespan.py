import logging
from contextlib import AsyncExitStack, asynccontextmanager
from typing import TYPE_CHECKING, Any

from fastmcp.server.lifespan import lifespan

from app.core.icons import IconRegistry
from app.core.logging import setup_logging


if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from fastapi import FastAPI
    from fastmcp import FastMCP


logger = logging.getLogger(__name__)


@asynccontextmanager
async def fastapi_lifespan(app: FastAPI) -> AsyncIterator[dict[str, Any]]:
    async with AsyncExitStack():
        setup_logging()

        try:
            yield
        finally:
            pass


@lifespan
async def fastmcp_lifespan(server: FastMCP) -> AsyncIterator[dict[str, Any]]:
    setup_logging()

    icon_registry = IconRegistry()

    try:
        yield {"icon_registry": icon_registry}
    finally:
        pass
