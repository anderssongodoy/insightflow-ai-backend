from app.application.ports.health_repository import HealthRepositoryPort
from app.domain.models import HealthStatus


class CheckHealthUseCase:
    def __init__(self, health_repository: HealthRepositoryPort) -> None:
        self._health_repository = health_repository

    def execute(self) -> HealthStatus:
        is_database_healthy = self._health_repository.is_healthy()
        return HealthStatus(
            status="ok" if is_database_healthy else "degraded",
            database="up" if is_database_healthy else "down",
        )
