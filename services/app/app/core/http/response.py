import logging
from typing import Any, TypeVar

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field


logger = logging.getLogger(__name__)

ResponseType = TypeVar("ResponseType")


class ResponseWrapper[ResponseType](BaseModel):
    model_config = ConfigDict(
        extra="ignore", validate_by_name=True, validate_by_alias=True, from_attributes=True
    )

    data: ResponseType = Field(
        default=...,
        description="The main response data.",
    )


class PaginatedResponseWrapper[ResponseType](BaseModel):
    model_config = ConfigDict(
        extra="ignore", validate_by_name=True, validate_by_alias=True, from_attributes=True
    )

    data: list[ResponseType] = Field(
        default=...,
        description="List of response data items.",
    )
    total: int = Field(
        default=...,
        description="Total number of items available.",
    )
    page: int = Field(
        default=...,
        description="Current page number.",
    )
    page_size: int = Field(
        default=...,
        alias="pageSize",
        description="Number of results per page",
    )
    total_pages: int = Field(
        default=...,
        alias="totalPages",
        description="Total number of pages",
    )


class ErrorResponse(BaseModel):
    model_config = ConfigDict(
        extra="ignore", validate_by_name=True, validate_by_alias=True, from_attributes=True
    )

    message: str = Field(
        default=...,
        description="A descriptive error message.",
    )
    status_code: int = Field(
        default=...,
        description="HTTP status code of the error.",
        alias="statusCode",
    )


class ErrorResponseWrapper(BaseModel):
    model_config = ConfigDict(
        extra="ignore", validate_by_name=True, validate_by_alias=True, from_attributes=True
    )

    error: ErrorResponse = Field(
        default=...,
        description="Error information if the request failed.",
    )


def create_response_model(
    model: type[BaseModel],
    *,
    wrapper: type[BaseModel] = ResponseWrapper,
) -> dict[int | str, dict[str, Any]]:
    """
    Create response model for OpenAPI documentation.

    For PaginatedResponseWrapper, pass the item model (e.g., User) and it will
    automatically be wrapped as PaginatedResponseWrapper[Movie] with data: list[User].

    Examples:
        - create_response_model(User) -> ResponseWrapper[User]
        - create_response_model(User, wrapper=PaginatedResponseWrapper) -> PaginatedResponseWrapper[User]
    """
    return {
        status.HTTP_200_OK: {
            "model": wrapper[model],
            "description": "Successful response",
        },
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponseWrapper,
            "description": "Bad request",
        },
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponseWrapper,
            "description": "Not authenticated",
        },
        status.HTTP_403_FORBIDDEN: {
            "model": ErrorResponseWrapper,
            "description": "Forbidden",
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponseWrapper,
            "description": "Not found",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ErrorResponseWrapper,
            "description": "Validation error",
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponseWrapper,
            "description": "Internal server error",
        },
    }
