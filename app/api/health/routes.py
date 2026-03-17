from fastapi import APIRouter

from app.api.health.models import HealthResponse
from app.core.http import ResponseWrapper, create_response_model
from app.core.logging import suppress_access_log


router = APIRouter(
    prefix="/health",
    tags=["health"],
)


@router.get(
    "/",
    responses=create_response_model(HealthResponse),
)
@suppress_access_log
async def health_check_route() -> ResponseWrapper[HealthResponse]:
    return ResponseWrapper(data=HealthResponse())
