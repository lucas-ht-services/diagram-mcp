from typing import TYPE_CHECKING

from fastapi.exceptions import HTTPException, RequestValidationError

from app.core.http.handler.exception import (
    http_exception_handler,
    http_validation_exception_handler,
)


if TYPE_CHECKING:
    from fastapi import FastAPI


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, http_validation_exception_handler)
