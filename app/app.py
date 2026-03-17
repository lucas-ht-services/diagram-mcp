from fastapi import FastAPI as FastAPIBase

from app.core.config import settings
from app.core.http.handler import register_exception_handlers
from app.core.lifespan import lifespan
from app.core.logging.suppress import install_access_log_filter


class FastAPI(FastAPIBase):
    def _setup_routers(self) -> None:
        from app.api import router as api_router

        self.include_router(api_router)

    def setup(self) -> None:
        super().setup()
        self._setup_routers()


app = FastAPI(
    debug=settings.debug,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)
install_access_log_filter(app)
register_exception_handlers(app)
