from typing import TYPE_CHECKING, Any

from fastapi import FastAPI as FastAPIBase
from fastmcp.utilities.lifespan import combine_lifespans

from app.core.config import settings
from app.core.http.handler import register_exception_handlers
from app.core.lifespan import fastapi_lifespan
from app.core.logging.suppress import install_access_log_filter
from app.mcp import mcp_app


if TYPE_CHECKING:

    class FastAPI(FastAPIBase): ...
else:

    class FastAPI(FastAPIBase):
        def setup_routers(self) -> None:
            from app.api import router as api_router

            self.include_router(api_router)

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            """
            Initialize the FastAPI app and register API routers.
            """
            super().__init__(*args, **kwargs)
            self.setup_routers()


fastapi_app = FastAPI(
    debug=settings.debug,
    lifespan=combine_lifespans(fastapi_lifespan, mcp_app.lifespan),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

install_access_log_filter(fastapi_app)
register_exception_handlers(fastapi_app)

fastapi_app.mount("/", mcp_app)
