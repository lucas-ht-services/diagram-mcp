import logging
from typing import TYPE_CHECKING

from fastapi import status
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.http.response import ErrorResponse, ErrorResponseWrapper


if TYPE_CHECKING:
    from fastapi import Request
    from fastapi.exceptions import HTTPException, RequestValidationError


logger = logging.getLogger(__name__)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    if exc.status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
        logger.error(
            "HTTP exception occurred",
            extra={
                "status_code": exc.status_code,
                "detail": exc.detail,
                "path": request.url.path,
                "method": request.method,
                "client_host": request.client.host if request.client else None,
            },
            exc_info=exc if settings.debug else None,
        )

    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponseWrapper(
            error=ErrorResponse(message=exc.detail, status_code=exc.status_code)
        ).model_dump(exclude_none=True),
    )


async def http_validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    logger.warning(
        "Validation error occurred",
        extra={
            "errors": exc.errors(),
            "path": request.url.path,
            "method": request.method,
            "client_host": request.client.host if request.client else None,
        },
    )

    error_messages = []
    for error in exc.errors():
        loc = " -> ".join(str(x) for x in error["loc"])
        error_messages.append(f"{loc}: {error['msg']}")

    message = "Validation error: " + "; ".join(error_messages)

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponseWrapper(
            error=ErrorResponse(message=message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)
        ).model_dump(exclude_none=True),
    )
