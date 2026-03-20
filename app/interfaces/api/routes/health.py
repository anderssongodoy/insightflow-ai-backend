from fastapi import APIRouter, Depends

from app.application.use_cases import CheckHealthUseCase
from app.core.responses import success_response
from app.interfaces.api.dependencies import get_check_health_use_case

router = APIRouter(tags=["health"])


@router.get("/health")
def health(check_health_use_case: CheckHealthUseCase = Depends(get_check_health_use_case)) -> dict[str, object]:
    return success_response(
        data=check_health_use_case.execute().to_dict(),
        message="Estado del servicio obtenido correctamente.",
    )
