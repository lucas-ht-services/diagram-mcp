from typing import TYPE_CHECKING, Any

from fastapi import FastAPI as FastAPIBase
from fastmcp import FastMCP as FastMCPBase
from fastmcp.utilities.lifespan import combine_lifespans

from app.core.config import settings
from app.core.http.handler import register_exception_handlers
from app.core.lifespan import lifespan
from app.core.logging.suppress import install_access_log_filter


if TYPE_CHECKING:

    class FastAPI(FastAPIBase): ...
else:

    class FastAPI(FastAPIBase):
        def setup_routers(self) -> None:
            from app.api import router as api_router

            self.include_router(api_router)

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            """Initialize the FastAPI app and register API routers."""
            super().__init__(*args, **kwargs)
            self.setup_routers()


class FastMCP(FastMCPBase):
    def setup_tools(self) -> None:
        import app.mcp.diagram.tools  # noqa: F401


mcp = FastMCP(name="diagram-mcp")
mcp.setup_tools()

mcp_app = mcp.http_app(path="/mcp", transport="streamable-http")

fastapi_app = FastAPI(
    debug=settings.debug,
    lifespan=combine_lifespans(lifespan, mcp_app.lifespan),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

install_access_log_filter(fastapi_app)
register_exception_handlers(fastapi_app)

fastapi_app.mount("/", mcp_app)
