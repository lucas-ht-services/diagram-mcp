import logging
from contextlib import AsyncExitStack, asynccontextmanager
from typing import TYPE_CHECKING

from app.core.logging import setup_logging
from app.mcp import mcp


if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from fastapi import FastAPI


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    setup_logging()

    mcp_app = mcp.http_app(transport="streamable-http")
    app.mount("/", mcp_app)

    async with AsyncExitStack() as stack:
        await stack.enter_async_context(mcp_app.lifespan(mcp_app))
        yield
